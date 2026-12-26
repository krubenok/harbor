"""Compare JSON sizes of native SDK values with the actual text of multi-call cells."""

import csv
import json
import sqlite3
import sys
from collections import Counter, defaultdict

from defaults import PANELS
from run import plan

FIELDS = "task model arm cell calls mixed variable value_bytes display_bytes".split()


def key(name, args):
    return name, json.dumps(args, sort_keys=True, separators=(",", ":"))


def cells(db, base):
    session = json.loads(base.with_suffix(".json").read_text())
    replies = base.with_suffix(".private").read_text().splitlines()[1:]
    sizes = json.loads(base.with_suffix(".sizes").read_text())
    available = Counter()
    lengths = defaultdict(set)
    for line, (_, size, *_) in zip(replies, sizes, strict=True):
        name, args, _ = json.loads(line)
        invocation = key(name, args)
        available[invocation] += 1
        lengths[invocation].add(size)
    parts = db.execute(
        """select data from session_part where session_id=? and type='tool'
           order by time_created, message_id, ordinal""",
        (session["session"],),
    )
    for i, (data,) in enumerate(parts, 1):
        state = json.loads(data)["state"]
        tools = state.get("metadata", {}).get("toolCalls", [])
        calls = [
            key(t["tool"][3:], t.get("input", {}))
            for t in tools
            if t["tool"].startswith("gw.") and t["status"] == "completed"
        ]
        for call in calls:
            available[call] -= 1
            assert available[call] >= 0
        if len(calls) < 2:
            continue
        # When repeated arguments yielded different sizes there is no safe
        # way to infer which particular response belonged to this cell.
        variable = any(len(lengths[k]) != 1 for k in calls)
        size = 0 if variable else sum(next(iter(lengths[k])) for k in calls)
        shown = sum(
            len(s["text"].encode())
            for s in state.get("content", [])
            if s["type"] == "text"
        )
        yield [
            session["task"],
            session["model"],
            session["arm"],
            i,
            len(calls),
            int(len(tools) != len(calls)),
            int(variable),
            size,
            shown,
        ]


def main(labels):
    db = sqlite3.connect(
        "file:home/.local/share/opencode/opencode-local.db?mode=ro", uri=True
    )
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    for label in labels:
        for _, task, m, _, view, arm, directory in plan(label):
            if view == "search":
                base = directory / "expanded/runs" / f"{task}-{m}-{arm}"
                writer.writerows(cells(db, base))
    db.close()


if __name__ == "__main__":
    main(sys.argv[1:] or PANELS)
