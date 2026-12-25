import asyncio
import json
import os
import sys
from collections import Counter
from pathlib import Path

from aiohttp import web
from ptcadapter import PTC

root = Path.cwd().parent
cli = root / "opencode/script/sep3676"
runs = Path("expanded/runs")
models = [
    "github-copilot/" + m
    for m in (
        "grok-4.7",
        "mai-code-2-flash",
        "claude-sonnet-5.6",
        "gpt-6.1-sol",
        "gpt-6-luna",
        "mai-code-2",
        "claude-haiku-5.5",
        "gpt-6.1-terra",
    )
]


def obj(props):
    return dict(
        type="object",
        properties=props,
        required=list(props),
        additionalProperties=False,
    )


def wrap(s):
    return obj({"result": s})


def catalog(b, typed):
    return [
        dict(
            t,
            outputSchema=t["outputSchema"]
            if typed or t["outputSchema"].get("type") == "object"
            else wrap(t["outputSchema"]),
        )
        for t in b.tools.values()
    ]


async def invoke(b, typed, name, args):
    s = b.tools[name]["outputSchema"]
    try:
        value, content = await b.call(name, args)
    except Exception as e:
        if isinstance(e, (AssertionError, ImportError)):
            raise
        msg = str(e) or type(e).__name__
        return (
            dict(isError=True, result=msg, resultSchema={"type": "string"})
            if typed
            else dict(isError=True, content=[dict(type="text", text=msg)])
        )
    if typed:
        return dict(result=value, resultSchema=s)
    return dict(
        content=content,
        structuredContent=value if s.get("type") == "object" else dict(result=value),
    )


async def trial(b, model, arm, base):
    typed = arm == "typed"
    counts = Counter()
    calls = []

    async def rpc(req):
        if req.headers.get("Origin") or req.host != f"127.0.0.1:{port}":
            raise web.HTTPForbidden()
        m = await req.json()
        method = m.get("method")
        if "id" not in m:
            return web.Response(status=202)
        if (
            method in ["tools/list", "tools/call"]
            and (req.path == "/sep-3676") != typed
        ):
            raise web.HTTPForbidden()
        counts[method] += 1
        if method == "initialize":
            v = dict(
                protocolVersion="2025-11-25",
                capabilities={"tools": {}},
                serverInfo=dict(name="benchmark", version="1"),
            )
        elif method == "server/discover":
            v = dict(supportedVersions=["draft-sep-3676"])
        elif method == "tools/list":
            v = dict(tools=catalog(b, typed))
        elif method == "tools/call":
            p = m["params"]
            v = await invoke(b, typed, p["name"], p.get("arguments", {}))
            calls.append([p["name"], v.get("isError", False), len(json.dumps(v))])
        elif method == "ping":
            v = {}
        else:
            return web.json_response(
                dict(
                    jsonrpc="2.0",
                    id=m["id"],
                    error={"code": -32601, "message": "unknown"},
                )
            )
        if req.path == "/sep-3676":
            v["resultType"] = "complete"
        return web.json_response(dict(jsonrpc="2.0", id=m["id"], result=v))

    app = web.Application()
    for path in ["/sse", "/sep-3676"]:
        app.router.add_post(path, rpc)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", 0).start()
    port = runner.addresses[0][1]
    cfg = json.loads((cli / "copilot.json").read_text())
    cfg["mcp"]["gw"].update(
        url=f"http://127.0.0.1:{port}/sse", protocol="legacy", codemode=True
    )
    cfg["mcp"] = {"servers": cfg["mcp"]}
    cfg["permission"] = {"*": "deny", "gw_*": "allow", "execute": "allow"}
    env = {k: v for k, v in os.environ.items() if not k.startswith("OPENCODE_")}
    env.update(
        OPENCODE_FLAGS="full_codemode,codemode_repl",
        OPENCODE_TOOLATHLON="1",
        OPENCODE_SEP3676=str(int(typed)),
        OPENCODE_SEP3676_PORT=str(port),
        OPENCODE_CONFIG_CONTENT=json.dumps(cfg),
    )
    prompt = (
        b.prompt
        + "\nUse the gw tools. Keep intermediate MCP results in persistent Code Mode variables. Pass values directly to later calls and return only what you need to decide next. Read again when the source may have changed."
    )
    try:
        with open(str(base) + ".stderr", "wb") as err:
            proc = await asyncio.create_subprocess_exec(
                str(cli / "cli"),
                "run",
                "--format",
                "json",
                "--model",
                model,
                prompt,
                stdout=-1,
                stderr=err,
                stdin=-3,
                env=env,
            )
            try:
                stdout, _ = await asyncio.wait_for(proc.communicate(), 900)
            finally:
                if proc.returncode is None:
                    proc.kill()
                    await proc.wait()
    finally:
        await runner.cleanup()
    Path(str(base) + ".log").write_bytes(stdout)
    Path(str(base) + ".calls").write_text(json.dumps(calls))
    events = [json.loads(l) for l in stdout.splitlines() if l.startswith(b"{")]
    parts = lambda typ: [e["part"] for e in events if e["type"] == typ]
    tokens = [p["tokens"] for p in parts("step_finish")]
    tools = Counter(p["tool"] for p in parts("tool_use"))
    print(base, counts, tools, len(tokens), flush=True)
    assert (
        proc.returncode == 0
        and not any(e["type"] == "error" for e in events)
        and counts["tools/list"]
        and bool(counts["server/discover"]) == typed
    )
    assert (
        tools["execute"]
        and not any(k.startswith("gw_") for k in tools)
        and calls
        and tokens
    )
    a = parts("text")
    grade = b.grade(a[-1]["text"] if a else "")
    reads = sum(x["cache"]["read"] for x in tokens)
    fresh = sum(x["input"] + x["cache"]["write"] for x in tokens)
    return dict(
        task=b.t,
        model=model,
        arm=arm,
        **grade,
        calls=len(calls),
        errors=sum(x[1] for x in calls),
        cells=tools["execute"],
        steps=len(tokens),
        input=fresh + reads,
        excl_reads=fresh,
        output=sum(x["output"] for x in tokens),
        session=events[0].get("sessionID"),
    )


async def one(t, m, a):
    base = runs / f"{t}-{m}-{a}"
    result = Path(str(base) + ".json")
    if result.exists():
        return
    b = PTC(t)
    await b.setup()
    row = await trial(b, models[m], a, base)
    result.write_text(json.dumps(row))
    print(t, m, a, row["passed"], row["input"], flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    asyncio.run(one(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
