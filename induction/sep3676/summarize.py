"""Reduce the pilot's mixed log to public metrics, with no raw model or tool data."""

import argparse
import csv
import json
import sys
from pathlib import Path


def summarize(path):
    events = [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.startswith("{")
    ]
    grades = [e for e in events if "passed" in e]
    counts = [e for e in events if "typed_lists" in e]
    if len(grades) != 1 or len(counts) != 1:
        raise ValueError(f"{path}: expected one graded run")
    grade, count = grades[0], counts[0]
    protocol = grade["protocol"]
    other = "legacy" if protocol == "typed" else "typed"
    calls = [e["mcp_tool"] for e in events if "mcp_tool" in e]
    if (
        not calls
        or len(calls) != count[protocol + "_calls"]
        or not count[protocol + "_lists"]
        or count[other + "_lists"]
        or count[other + "_calls"]
    ):
        raise ValueError(f"{path}: mixed or missing MCP traffic")
    tools = [e for e in events if "tool" in e]
    modes = {
        "code" if e["tool"] == "execute" else "direct"
        for e in tools
        if e["tool"] == "execute" or e["tool"].startswith("gw_")
    }
    if modes != {grade["mode"]}:
        raise ValueError(f"{path}: unexpected agent tool path")
    steps = [e["tokens"] for e in events if "tokens" in e]
    if not steps or not all(isinstance(s, dict) for s in steps):
        raise ValueError(f"{path}: missing token data")
    return dict(
        model=grade["model"],
        protocol=protocol,
        mode=grade["mode"],
        passed=grade["passed"],
        mcp_calls=len(calls),
        model_steps=len(steps),
        agent_tool_errors=sum(t["status"] == "error" for t in tools),
        input_uncached=sum(t["input"] for t in steps),
        cache_read=sum(t["cache"]["read"] for t in steps),
        cache_write=sum(t["cache"]["write"] for t in steps),
        output=sum(t["output"] for t in steps),
        reasoning=sum(t["reasoning"] for t in steps),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("logs", nargs="+", type=Path)
    rows = [summarize(path) for path in parser.parse_args().logs]
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
