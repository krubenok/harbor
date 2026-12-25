import asyncio
import json
import os
from collections import Counter
from contextlib import asynccontextmanager
from pathlib import Path

BASELINE = os.environ.get("SEP3676_BASELINE", "2026-07-28")
if BASELINE not in ("2025-11-25", "2026-07-28"):
    raise ValueError("Invalid baseline")


@asynccontextmanager
async def gateway(benchmark, arm, base):
    """Keep simulated state in Python. All MCP traffic goes through the SDK."""
    assert arm in ("legacy", "typed")
    wire, calls, errors, values = [], [], [], []
    counts = Counter()
    process = await asyncio.create_subprocess_exec(
        "node",
        "expanded/gateway.mjs",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        limit=16 * 1024 * 1024,
    )

    assert process.stdin is not None and process.stdout is not None
    stdin, stdout = process.stdin, process.stdout

    async def write(message):
        stdin.write(json.dumps(message, allow_nan=False).encode() + b"\n")
        await stdin.drain()

    async def handle():
        async for line in stdout:
            event = json.loads(line)
            if event["kind"] == "fault":
                errors.append(event["error"])
                print("Gateway rejected a request:", event["error"], flush=True)
                continue
            if event["kind"] == "wire":
                wire.append(event)
                counts[event["method"]] += 1
                if event["method"] == "tools/call":
                    calls.append([event["name"], event["error"], event["bytes"]])
                continue
            assert event["kind"] == "invoke"
            try:
                result, _ = await benchmark.call(event["name"], event["args"])
                reply = {"result": result}
                # Snapshot before any later simulator writes mutate this value.
                values.append(
                    json.dumps([event["name"], event["args"], result], allow_nan=False)
                )
            # The simulator raises provider-specific business errors. The SDK converts them to tool errors.
            except Exception as error:  # noqa: BLE001
                if isinstance(error, (AssertionError, ImportError)):
                    errors.append(str(error))
                reply = {"error": str(error) or type(error).__name__}
            await write({"id": event["id"], **reply})

    try:
        await write(
            {"arm": arm, "baseline": BASELINE, "tools": list(benchmark.tools.values())}
        )
        ready = json.loads(await asyncio.wait_for(stdout.readline(), 30))
        assert ready["kind"] == "ready"
        reader = asyncio.create_task(handle())
        try:
            yield ready["port"], counts, calls
        finally:
            stdin.close()
            await asyncio.wait_for(reader, 15)
            await asyncio.wait_for(process.wait(), 15)
            Path(str(base) + ".wire").write_text(json.dumps(wire))
            # Local only. Never publish arguments, results or the simulator state.
            Path(str(base) + ".private").write_text(
                json.dumps({"catalog": list(benchmark.tools.values())})
                + "\n"
                + "\n".join(values)
            )
            assert not errors, errors[:2]
            assert process.returncode == 0
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
