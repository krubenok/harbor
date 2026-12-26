import asyncio
import json
import os
import sys
from collections import Counter
from pathlib import Path

from gateway import BASELINE, gateway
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


async def trial(b, model, arm, base):
    typed = arm == "typed"
    legacy = not typed and BASELINE == "2025-11-25"
    async with gateway(b, arm, base) as (port, counts, calls):
        cfg = json.loads((cli / "copilot.json").read_text())
        cfg["mcp"]["gw"].update(
            url=f"http://127.0.0.1:{port}/sse",
            protocol="legacy" if legacy else "2026-07-28",
            codemode=True,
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
        if os.environ.get("SEP3676_VIEW") == "stubs":
            env["OPENCODE_SEP3676_STUBS"] = "gw"
        if os.environ.get("SEP3676_CUE") == "1":
            env["OPENCODE_SEP3676_GUIDANCE"] = "types"
        if typed and os.environ.get("SEP3676_ROWS") == "1":
            env["OPENCODE_SEP3676_ROWS"] = "1"
        prompt = (
            b.prompt
            + "\nUse the gw tools. Keep intermediate MCP results in persistent Code Mode variables. Pass values directly to later calls and return only what you need to decide next. Read again when the source may have changed."
        )
        # The CLI inherits this descriptor. No synchronous writes happen on this loop.
        with open(str(base) + ".stderr", "wb") as err:  # noqa: ASYNC230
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
    Path(str(base) + ".log").write_bytes(stdout)
    Path(str(base) + ".calls").write_text(json.dumps(calls))
    assert proc.returncode == 0
    return score(b, model, arm, base, stdout, counts, calls)


def score(b, model, arm, base, stdout, counts, calls):
    typed = arm == "typed"
    legacy = not typed and BASELINE == "2025-11-25"
    events = [json.loads(line) for line in stdout.splitlines() if line.startswith(b"{")]

    def parts(typ):
        return [e["part"] for e in events if e["type"] == typ]

    tokens = [p["tokens"] for p in parts("step_finish")]
    tools = Counter(p["tool"] for p in parts("tool_use"))
    print(base, counts, tools, len(tokens), flush=True)
    assert (
        not any(e["type"] == "error" for e in events)
        and counts["tools/list"]
        and bool(counts["initialize"]) == legacy
        and bool(counts["server/discover"]) != legacy
        and counts["tools/call"] == len(calls)
    )
    assert not b.invalid, "Simulator returned a value outside its schema"
    # Count a model that stopped without using a discovered tool. Never
    # rerun a refusal, which would bias both success and input accounting.
    assert set(tools) <= {"execute"} and (tools["execute"] or not calls) and tokens
    assert parts("step_finish")[-1]["reason"] == "stop"
    a = parts("text")
    grade = b.grade(a[-1]["text"] if a else "")
    reads = sum(x["cache"]["read"] for x in tokens)
    fresh = sum(x["input"] + x["cache"]["write"] for x in tokens)
    return dict(
        task=b.t,
        protocol="draft-sep-3676" if typed else BASELINE,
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
    runs.mkdir(parents=True, exist_ok=True)
    base = runs / f"{t}-{m}-{a}"
    result = Path(str(base) + ".json")
    if result.exists():
        saved = json.loads(result.read_text())
        expected = "draft-sep-3676" if a == "typed" else BASELINE
        assert (saved["task"], saved["model"], saved["arm"], saved["protocol"]) == (
            t,
            models[m],
            a,
            expected,
        )
        return
    b = PTC(t)
    await b.setup()
    if base.with_suffix(".log").exists():
        # A completed no-call trace needs no simulator-state reconstruction.
        # Never silently repeat a failed run that might have changed state.
        calls = json.loads(base.with_suffix(".calls").read_text())
        assert not calls, "Review the interrupted run before a retry"
        counts = Counter(
            e["method"] for e in json.loads(base.with_suffix(".wire").read_text())
        )
        row = score(
            b, models[m], a, base, base.with_suffix(".log").read_bytes(), counts, calls
        )
    else:
        row = await trial(b, models[m], a, base)
    result.write_text(json.dumps(row))
    print(t, m, a, row["passed"], row["input"], flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    asyncio.run(one(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
