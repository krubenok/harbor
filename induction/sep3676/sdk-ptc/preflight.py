"""Run the real catalog and a success and rejection on each SDK arm without inference."""

import asyncio
import csv
import json
from pathlib import Path

from gateway import BASELINE, gateway
from ptcadapter import PTC


async def main():
    for task in csv.DictReader(Path("expanded/selection.csv").read_text().splitlines()):
        values = []
        for arm in ("legacy", "typed"):
            benchmark = PTC(task["id"])
            await benchmark.setup()
            name = next(
                name
                for name, tool in benchmark.tools.items()
                if ("-get_" in name or "-list_" in name)
                and not tool["inputSchema"].get("required")
            )
            async with gateway(benchmark, arm, Path("expanded/check-" + arm)) as (
                port,
                counts,
                calls,
            ):
                process = await asyncio.create_subprocess_exec(
                    "bun",
                    "expanded/preflight.mjs",
                    f"http://127.0.0.1:{port}/sse",
                    arm,
                    name,
                    str(len(benchmark.tools)),
                    stdout=asyncio.subprocess.PIPE,
                )
                output, _ = await process.communicate()
                assert process.returncode == 0 and output
                value = json.loads(output)
                if (
                    BASELINE == "2025-11-25"
                    and arm == "legacy"
                    and benchmark.tools[name]["outputSchema"].get("type") != "object"
                ):
                    value = value["result"]
                values.append(value)
            assert not benchmark.invalid
            assert [call[1] for call in calls] == [False, True]
            print(task["id"], arm, len(benchmark.tools), dict(counts), flush=True)
        assert values[0] == values[1]


if __name__ == "__main__":
    asyncio.run(main())
