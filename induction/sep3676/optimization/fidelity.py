"""Aggregate private replay sizes only after every expected value has round-tripped."""

import csv
import json
import sys
from collections import Counter, defaultdict

from run import plan


def totals(label):
    groups = defaultdict(Counter)
    for _, task, m, _, view, arm, directory in plan(label):
        counts = groups[view]
        base = directory / "expanded/runs" / f"{task}-{m}-{arm}"
        session = json.loads(base.with_suffix(".json").read_text())
        calls = json.loads(base.with_suffix(".sizes").read_text())
        assert len(calls) == session["calls"] - session["errors"]
        counts["sessions"] += 1
        for kind, value, released, draft, short in calls:
            assert kind in {"object", "array", "string", "number", "boolean", "null"}
            assert 0 < value < min(released, draft, short)
            counts.update(
                values=1,
                value_bytes=value,
                released_bytes=released,
                draft_bytes=draft,
                short_bytes=short,
            )
            counts[kind] += 1
    return groups


if __name__ == "__main__":
    fields = "sessions values object array string number boolean null value_bytes released_bytes draft_bytes short_bytes".split()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["group", "view", *fields])
    for label in sys.argv[1:]:
        for view, sizes in sorted(totals(label).items()):
            writer.writerow([label, view, *(sizes[field] for field in fields)])
