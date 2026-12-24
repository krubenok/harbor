"""Workbook pilot. Run from the parent of harbor, toolathlon and opencode."""

import argparse
import ast
import asyncio
import json
import os
import re
import runpy
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import smoke
from aiohttp import web

folder = Path(__file__).resolve().parents[1] / "tasks/toolathlon"


def local_check(task):
    grader = (
        "check_local_improved.py"
        if task.name == "excel-data-transformation"
        else "check_local.py"
    )
    path = task / "evaluation" / grader
    if task.name not in smoke.PDF_TASKS:
        return runpy.run_path(str(path))["check_local"]
    # Load only the two upstream pure functions the graders import. Importing
    # all of helper.py also pulls in cloud provider clients and agent configuration.
    source = task.parents[2] / "utils/general/helper.py"
    module = ast.parse(source.read_text())
    module.body = [
        f
        for f in module.body
        if isinstance(f, ast.FunctionDef) and f.name in {"normalize_str", "read_jsonl"}
    ]
    helpers = ModuleType("utils.general.helper")
    helpers.__dict__.update(json=json, re=re)
    exec(compile(module, str(source), "exec"), helpers.__dict__)
    with patch.dict(sys.modules, {"utils.general.helper": helpers}):
        return runpy.run_path(str(path))["check_local"]


async def pilot(app, gateway, work, task, root, options):
    seen = set()
    counts = {"typed_calls": 0, "legacy_calls": 0, "typed_lists": 0, "legacy_lists": 0}

    async def legacy(request):
        msg = await request.json()
        method = msg.get("method")
        if options.typed and method in ("tools/list", "tools/call"):
            raise web.HTTPForbidden()
        if "id" not in msg:
            return web.Response(status=202)
        rpc = {"jsonrpc": "2.0", "id": msg["id"]}
        if method == "initialize":
            result = {
                "protocolVersion": "2025-03-26",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": options.task, "version": "1"},
            }
        elif method == "tools/list":
            counts["legacy_lists"] += 1
            result = {"tools": gateway.registry.list_tools()}
        elif method == "tools/call" and gateway.registry.get(msg["params"]["name"]):
            counts["legacy_calls"] += 1
            result = (await gateway.core.handle_json_rpc(msg))["result"]
        elif method == "ping":
            result = {}
        else:
            return web.json_response(
                dict(rpc, error={"code": -32601, "message": "Unknown method"})
            )
        return web.json_response(dict(rpc, result=result))

    @web.middleware
    async def check(request, handler):
        if request.headers.get("Origin") or request.host != f"127.0.0.1:{port}":
            raise web.HTTPForbidden()
        if request.method == "POST":
            msg = await request.json()
            if request.path == "/sep-3676":
                if msg.get("method") == "tools/list":
                    counts["typed_lists"] += 1
                if msg.get("method") == "tools/call":
                    counts["typed_calls"] += 1
            if msg.get("method") == "tools/call":
                params = msg["params"]
                event = {"mcp_tool": params["name"]}
                if options.reuse:
                    key = (
                        params["name"],
                        json.dumps(params.get("arguments", {}), sort_keys=True),
                    )
                    event["repeat"] = key in seen
                    seen.add(key)
                print(json.dumps(event))
                if params["name"].startswith("excel-"):
                    for key, value in params.get("arguments", {}).items():
                        if "path" in key and not Path(value).resolve().is_relative_to(
                            work
                        ):
                            raise web.HTTPForbidden()
        return await handler(request)

    app.middlewares.append(check)
    app.router.add_post("/sse", legacy)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", 0).start()
    port = runner.addresses[0][1]
    try:
        cli = root / "opencode/script/sep3676"
        config = json.loads((cli / "copilot.json").read_text())
        config["mcp"]["gw"].update(
            url=f"http://127.0.0.1:{port}/sse",
            protocol="legacy",
            codemode=options.mode == "code",
        )
        config["mcp"] = {"servers": config["mcp"]}
        config["permission"] = {
            "*": "deny",
            "gw_*": "allow",
            "execute": "allow" if options.mode == "code" else "deny",
        }
        env = dict(
            os.environ,
            OPENCODE_TOOLATHLON="1",
            OPENCODE_SEP3676_PORT=str(port),
            OPENCODE_SEP3676_ROWS=str(int(options.rows)),
            OPENCODE_SEP3676_GUIDANCE=str(int(options.guidance)),
            OPENCODE_CONFIG_CONTENT=json.dumps(config),
            OPENCODE_SEP3676=str(int(options.typed)),
        )
        if options.reuse:
            env["OPENCODE_FLAGS"] = "full_codemode,codemode_repl"
        env.pop("OPENCODE_CONFIG", None)
        args = ["mcp", "list"]
        if options.model:
            args = [
                "run",
                "--format",
                "json",
                "--model",
                options.model,
                (folder / options.task / "instruction.md").read_text()
                + f"\nYour task workspace is {work}. Use the gw tools.",
            ]
        if options.model and options.reuse:
            args[-1] += (
                "\nKeep intermediate MCP results in persistent Code Mode variables. "
                "Pass values directly to later calls and return only what you need to decide next. "
                "Read again when the source may have changed."
            )
        proc = await asyncio.create_subprocess_exec(
            str(cli / "cli"),
            *args,
            env=env,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
        )
        try:
            stdout, _ = await asyncio.wait_for(
                proc.communicate(), 900 if options.model else 60
            )
        except BaseException:
            if proc.returncode is None:
                proc.kill()
                await proc.wait()
            raise
        print(json.dumps(counts))
        if options.model:
            modes = set()
            for line in stdout.splitlines():
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                part = event.get("part", {})
                if event.get("type") == "tool_use":
                    if part["tool"] == "execute":
                        modes.add("code")
                    if part["tool"].startswith("gw_"):
                        modes.add("direct")
                    print(
                        json.dumps(
                            {"tool": part["tool"], "status": part["state"]["status"]}
                        )
                    )
                elif event.get("type") == "step_finish":
                    print(
                        json.dumps(
                            {"tokens": part.get("tokens"), "finish": part.get("reason")}
                        )
                    )
                elif event.get("type") == "error":
                    raise RuntimeError(
                        "OpenCode error: " + event["error"].get("name", "unknown")
                    )
        else:
            print(stdout.decode())
        arm = "typed" if options.typed else "legacy"
        if not options.model and "connected" not in stdout.decode():
            raise RuntimeError("OpenCode MCP connection failed")
        if (
            proc.returncode
            or not counts[arm + "_lists"]
            or counts[("legacy" if options.typed else "typed") + "_lists"]
        ):
            raise RuntimeError("OpenCode did not discover the expected catalog")
        if options.model:
            if not counts[arm + "_calls"]:
                raise RuntimeError("No tool calls through the selected endpoint")
            if modes != {options.mode}:
                raise RuntimeError(f"Expected {options.mode}, observed {sorted(modes)}")
            check_local = local_check(task)
            try:
                ok, reason = check_local(str(work), str(task / "groundtruth_workspace"))
            except (FileNotFoundError, json.JSONDecodeError) as exc:
                if (
                    options.task != "course-schedule"
                    or not (
                        task / "groundtruth_workspace/exam_schedule.jsonl"
                    ).is_file()
                ):
                    raise
                ok, reason = (
                    False,
                    f"Missing or malformed exam_schedule.jsonl ({type(exc).__name__})",
                )
            except KeyError as exc:
                # The upstream market grader exits 1 for missing workbook columns.
                if options.task != "excel-market-research":
                    raise
                ok, reason = False, f"Market workbook missing expected key: {exc}"
            print(
                json.dumps(
                    dict(
                        task=options.task,
                        guidance=options.guidance,
                        rows=options.rows,
                        reuse=options.reuse,
                        constants=options.constants,
                        model=options.model,
                        mode=options.mode,
                        protocol=arm,
                        passed=ok,
                        reason=reason,
                    )
                )
            )
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--typed", action="store_true")
    parser.add_argument("--mode", choices=["direct", "code"], default="direct")
    parser.add_argument(
        "--model",
        choices=[
            "github-copilot/claude-haiku-5.5",
            "github-copilot/gpt-6.1-terra",
            "github-copilot/claude-sonnet-5.5",
            "github-copilot/gpt-6.1-sol",
        ],
    )
    parser.add_argument("--guidance", action="store_true")
    parser.add_argument("--rows", action="store_true")
    parser.add_argument(
        "--task",
        choices=[
            "sales-accounting",
            "excel-data-transformation",
            "excel-market-research",
            *smoke.PDF_TASKS,
        ],
        default="sales-accounting",
    )
    parser.add_argument("--constants", action="store_true")
    parser.add_argument("--reuse", action="store_true")
    args = parser.parse_args()
    if args.reuse and (args.mode != "code" or args.rows or args.guidance):
        parser.error("--reuse requires plain --mode code")
    if args.constants and not args.rows:
        parser.error("--constants requires --rows")
    if args.rows and not (args.typed and args.mode == "code" and not args.guidance):
        parser.error("--rows requires --typed --mode code without --guidance")
    if args.guidance and not (args.typed and args.mode == "code"):
        parser.error("--guidance requires --typed --mode code")
    asyncio.run(smoke.main(Path.cwd(), pilot, args))
