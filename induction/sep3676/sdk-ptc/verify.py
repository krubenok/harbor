"""Cross-check private OpenCode sessions, SDK wire observations and the exported rows."""

import csv
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from gateway import BASELINE
from jsonschema import Draft202012Validator
from trial import models

root = Path("expanded")
runs = root / "runs"
database = sqlite3.connect(
    "file:../home/.local/share/opencode/opencode-local.db?mode=ro", uri=True
)


def invocation(name, args):
    return name, json.dumps(args, sort_keys=True, separators=(",", ":"))


def trace(sid, catalog):
    inputs = {t["name"]: Draft202012Validator(t["inputSchema"]) for t in catalog}
    invocations, invalid = Counter(), Counter()
    completed, interrupted = Counter(), Counter()
    for (raw,) in database.execute(
        "select data from session_part where session_id=? and type='tool'", (sid,)
    ):
        cell = json.loads(raw)
        assert cell["name"] == "execute"
        state = cell["state"]
        content = "".join(
            c["text"] for c in state.get("content", []) if c["type"] == "text"
        )
        for phrase in (
            "ECONNRESET",
            "ECONNREFUSED",
            "ETIMEDOUT",
            "fetch failed",
            "Invalid server result",
            "Invalid tool value",
            "Tool data too complex",
            "Local resource limit exceeded",
            "Output validation error",
            "Malformed tool error",
            "Unexpected benchmark protocol revision",
        ):
            assert phrase not in content, phrase
        for tool in state.get("metadata", {}).get("toolCalls", []):
            if tool["tool"].startswith("gw."):
                name = tool["tool"][3:]
                invocations[name, tool["status"]] += 1
                key = invocation(name, tool.get("input", {}))
                if tool["status"] == "completed":
                    completed[key] += 1
                elif tool["status"] == "interrupted":
                    interrupted[key] += 1
                if (
                    tool["status"] == "error"
                    and name in inputs
                    and not inputs[name].is_valid(tool.get("input", {}))
                ):
                    invalid[name] += 1
    return invocations, invalid, completed, interrupted


def background_repeats(sid, extra, completed, values):
    """Count gateway records with no separate foreground call entry.

    A background receipt has a jobID but no toolCalls. Only accept repeats of
    independently matched arguments with identical responses and a completed
    job that names the same tool. Keep them separate from matched calls.
    """
    if not extra:
        return Counter()
    notices = {
        meta["jobID"]
        for (raw,) in database.execute(
            "select data from session_message where session_id=? and type='synthetic'",
            (sid,),
        )
        if (meta := json.loads(raw).get("metadata", {})).get("source") == "codemode"
        and meta.get("state") == "completed"
    }
    scripts = {}
    for (raw,) in database.execute(
        "select data from session_part where session_id=? and type='tool'", (sid,)
    ):
        state = json.loads(raw)["state"]
        meta = state.get("metadata", {})
        job = meta.get("jobID")
        if job in notices and not meta.get("toolCalls"):
            scripts[job] = state["input"]["code"]
    replies = {}
    for name, args, result in values:
        key = invocation(name, args)
        if key in extra:
            encoded = json.dumps(result, sort_keys=True)
            assert replies.setdefault(key, encoded) == encoded
    repeated = Counter()
    for key, n in extra.items():
        name, _ = key
        assert key in replies
        assert n <= completed[key] * sum(name in code for code in scripts.values())
        repeated[name] += n
    return repeated


def verify(row, *, check_background=False):
    task, model, arm = (row[k] for k in ("task", "model", "arm"))
    base = runs / f"{task}-{models.index(model)}-{arm}"
    data = json.loads(base.with_suffix(".json").read_text())
    assert all(
        str(value) == row[key]
        for key, value in data.items()
        if key not in {"session", "detail"}
    )
    calls = json.loads(base.with_suffix(".calls").read_text())
    wire = json.loads(base.with_suffix(".wire").read_text())
    typed = arm == "typed"
    revision = "draft-sep-3676" if typed else BASELINE
    assert revision == row["protocol"]
    assert all(
        t["kind"] == "wire" and t["version"] == revision and t["bytes"] > 0
        for t in wire
    )
    handshake = "initialize" if revision == "2025-11-25" else "server/discover"
    assert wire[0]["method"] == handshake
    expected = {handshake, "tools/list"}
    if calls:
        expected.add("tools/call")
    assert {t["method"] for t in wire} == expected
    listings = [t for t in wire if t["method"] == "tools/list"]
    assert listings
    if calls:
        assert wire.index(listings[0]) < next(
            i for i, t in enumerate(wire) if t["method"] == "tools/call"
        )
    observed = [
        [t["name"], t["error"], t["bytes"]] for t in wire if t["method"] == "tools/call"
    ]
    assert observed == calls and len(calls) == data["calls"]
    assert sum(v[1] for v in calls) == data["errors"]
    raw = base.with_suffix(".private").read_text().splitlines()
    catalog = json.loads(raw[0])["catalog"]
    invocations, invalid, completed, interrupted = trace(data["session"], catalog)
    # Match actual arguments too. A completed Code Mode promise must have a
    # successful wire value. A sibling interrupted by a failed cell can have
    # reached the server or have stopped before its request was dispatched.
    values = [json.loads(line) for line in raw[1:]]
    successes = Counter(invocation(name, args) for name, args, _ in values)
    assert completed <= successes
    extra = successes - (completed + interrupted)
    assert not extra or (check_background and not interrupted and not data["errors"])
    repeated = background_repeats(data["session"], extra, completed, values)
    assert Counter(
        name for (name, _), n in successes.items() for _ in range(n)
    ) == Counter(name for name, err, _ in calls if not err)
    assert all(entry["tools"] == len(catalog) for entry in listings)
    names = Counter(name for name, _, _ in calls)
    errors = Counter(name for name, err, _ in calls if err)
    per_tool = Counter()
    for (name, status), n in invocations.items():
        assert status in {"completed", "error", "interrupted"}
        per_tool[name] += n
    # Reconcile the foreground ledger only after accounting for every wire call.
    assert repeated <= names
    names.subtract(repeated)
    assert names <= per_tool
    blocked, unmatched = Counter(), Counter()
    for name, attempts in per_tool.items():
        # Count only excess error events independently confirmed invalid by
        # the catalog. No successful cell can be explained away this way.
        blocked[name] = max(0, invocations[name, "error"] - errors[name])
        assert blocked[name] <= invalid[name], name
        unmatched[name] = attempts - names[name] - blocked[name]
        assert 0 <= unmatched[name] <= invocations[name, "interrupted"], name
    assert per_tool.total() == names.total() + blocked.total() + unmatched.total()
    assert row["reuse"] == str(bool(data["cells"])) and row["complexity_steps"] == "0"
    return {
        **row,
        "catalog_entries": len(catalog),
        "blocked_arguments": blocked.total(),
        **({"background_repeats": repeated.total()} if check_background else {}),
        "list_response_bytes": sum(t["bytes"] for t in listings),
        "call_response_bytes": sum(v[2] for v in calls),
        "interrupted_promises": interrupted.total(),
        "interrupted_without_reply": unmatched.total(),
    }


def main():
    with (root / "replay.csv").open(newline="") as source:
        rows = list(csv.DictReader(source))
    with (root / "selection.csv").open(newline="") as source:
        tasks = [r["id"] for r in csv.DictReader(source) if r["split"] == "main"]
    assert sys.argv[1] in ("pilot", "all", "typed")
    assert sys.argv[2:] in ([], ["--background-repeats"])
    cohort = models if sys.argv[1] == "all" else models[6:]
    arms = ("typed",) if sys.argv[1] == "typed" else ("legacy", "typed")
    expected = {(t, m, a) for t in tasks for m in cohort for a in arms}
    assert {(r["task"], r["model"], r["arm"]) for r in rows} == expected and len(
        rows
    ) == len(expected)
    verified = []
    for row in rows:
        try:
            verified.append(verify(row, check_background=bool(sys.argv[2:])))
        except AssertionError as error:
            raise AssertionError(
                (row["task"], row["model"], row["arm"], error.args)
            ) from error
    with (root / "verified.csv").open("w", newline="") as output:
        writer = csv.DictWriter(
            output, fieldnames=list(verified[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(verified)
    print(
        len(rows), "sessions matched", sum(int(r["calls"]) for r in rows), "MCP calls"
    )


if __name__ == "__main__":
    main()
