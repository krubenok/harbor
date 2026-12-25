"""Audit the raw traces locally, without sharing them."""

import json
from collections import Counter
from pathlib import Path

stats = Counter()
for p in sorted(Path("expanded/runs").glob("*.json")):
    row = json.loads(p.read_text())
    events = [
        json.loads(s)
        for s in p.with_suffix(".log").read_bytes().splitlines()
        if s.startswith(b"{")
    ]
    calls = json.loads(p.with_suffix(".calls").read_text())
    assert len(calls) == row["calls"]
    assert sum(c[1] for c in calls) == row["errors"]
    assert not any(e["type"] == "error" for e in events)
    tools = [e["part"] for e in events if e["type"] == "tool_use"]
    assert len(tools) == row["cells"] and all(t["tool"] == "execute" for t in tools)
    assert [e["part"]["reason"] for e in events if e["type"] == "step_finish"][
        -1
    ] == "stop", p
    stats["sessions"] += 1
    stats["execute cells"] += len(tools)
    stats["MCP calls"] += len(calls)
    stats["tool errors"] += row["errors"]
    for t in tools:
        display = str(t["state"].get("output", ""))
        for name in [
            "Invalid tool value",
            "Malformed tool error",
            "Local resource limit exceeded",
            "Tool data too complex",
            "Toolathlon protocol error",
        ]:
            if name in display:
                stats[name] += 1
print(dict(stats))
