"""Recompute the paired study from redacted CSV files using the standard library."""

import csv
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

RELEASED = "2026-07-28"
DRAFT = "draft-sep-3676"
FARE_TASKS = {"ptc_multi_group_dinner_0", "ptc_yelp_uber_food_boba_route_0"}


def read(path):
    with Path(path).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def table(headers, rows, *, last=False):
    lines = [[str(x) for x in row] for row in [headers, *rows]]
    widths = [max(3, *map(len, values)) for values in zip(*lines, strict=True)]
    lines.insert(1, ["-" * w for w in widths])
    for row in lines:
        print(
            "| "
            + " | ".join(value.ljust(w) for value, w in zip(row, widths, strict=True))
            + " |"
        )
    if not last:
        print()


def pairs_from(rows):
    groups = defaultdict(dict)
    for row in rows:
        arm = row["arm"]
        key = row["task"], row["model"]
        assert arm not in groups[key]
        assert row["protocol"] == {"legacy": RELEASED, "typed": DRAFT}[arm]
        assert row["passed"] in ("True", "False")
        assert (
            row["reuse"] == str(int(row["cells"]) > 0)
            and row["complexity_steps"] == "0"
        )
        assert int(row["input"]) == int(row["excl_reads"]) + int(row["cache_read"])
        assert int(row["excl_reads"]) == int(row["input_uncached"]) + int(
            row["cache_write"]
        )
        assert int(row["cells"]) > 0 or int(row["calls"]) == 0
        groups[key][arm] = row
    assert len(groups) == len({k[0] for k in groups}) * len({k[1] for k in groups})
    return [(group["legacy"], group["typed"]) for group in groups.values()]


def win(row):
    return int(row["passed"] == "True")


def delta(a, b):
    return (b / a - 1) * 100


def change(a, b):
    if not a:
        return "n/a"
    percent = delta(a, b)
    return f"{percent:+.1f}%" if abs(percent) >= 0.05 else "0.0%"


def totals(pairs, key):
    return tuple(
        sum(int(row[key]) for row in side) for side in zip(*pairs, strict=True)
    )


def outcome(label, pairs):
    a, b = zip(*pairs, strict=True)
    return [
        label,
        len(pairs),
        sum(map(win, a)),
        sum(map(win, b)),
        sum(win(x) > win(y) for x, y in pairs),
        sum(win(y) > win(x) for x, y in pairs),
        change(*totals(pairs, "input")),
        change(*totals(pairs, "excl_reads")),
        change(*totals(pairs, "output")),
    ]


def task_resampling(pairs):
    # Keep all models on a sampled task together. The interval describes
    # sensitivity to the task mix, conditional on these calls and models.
    items = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0])
    for x, y in pairs:
        contribution = [
            1,
            win(x),
            win(y),
            int(x["input"]),
            int(y["input"]),
            int(x["excl_reads"]),
            int(y["excl_reads"]),
        ]
        for i, v in enumerate(contribution):
            items[x["task"]][i] += v
    tasks = [items[k] for k in sorted(items)]
    rng = random.Random(3676)
    draws = []
    for _ in range(20000):
        sample = rng.choices(tasks, k=len(tasks))
        n, a, b, x, y, g, h = (sum(vals) for vals in zip(*sample, strict=True))
        draws.append(((b - a) / n * 100, delta(x, y), delta(g, h)))
    table(
        ["Measure", "2.5th percentile", "97.5th percentile"],
        [
            [label, f"{sorted(v)[499]:+.1f}", f"{sorted(v)[19499]:+.1f}"]
            for label, v in zip(
                [
                    "Pass rate change (points)",
                    "Input change (%)",
                    "Excluding cache reads (%)",
                ],
                zip(*draws, strict=True),
                strict=True,
            )
        ],
    )


def matched_sizes(rows, data):
    expected = {
        (r["task"], r["model"], r["arm"]): int(r["calls"]) - int(r["errors"])
        for r in rows
    }
    seen = Counter()
    samples = []
    for record in data:
        k = record["task"], record["model"], record["source_arm"]
        assert k in expected and int(record["index"]) == seen[k]
        seen[k] += 1
        size, a, b, short = (
            int(record[c])
            for c in (
                "value_bytes",
                "released_bytes",
                "typed_bytes",
                "released_short_text_bytes",
            )
        )
        assert min(a, b, short) > size > 0
        samples.append((size, a, b, short))
    assert seen == Counter(expected)
    groups = [
        ("All", samples),
        ("Below 256 bytes", [r for r in samples if r[0] < 256]),
        ("256 to 1,023 bytes", [r for r in samples if 256 <= r[0] < 1024]),
        ("At least 1,024 bytes", [r for r in samples if r[0] >= 1024]),
    ]
    output = []
    for name, subset in groups:
        a = sum(s[1] for s in subset)
        b = sum(s[2] for s in subset)
        short = sum(s[3] for s in subset)
        output.append(
            [
                name,
                len(subset),
                f"{a:,}",
                f"{b:,}",
                change(a, b),
                sum(s[2] < s[1] for s in subset),
                f"{short:,}",
                change(short, b),
            ]
        )
    print("## Same successful values replayed through both SDK encodings\n")
    print(
        "Released bytes include the default compatibility text. The last two columns use a separate released replay with just `OK` for text. Both changes compare draft bytes with the respective released total. Draft smaller counts calls against the default.\n"
    )
    table(
        [
            "JSON value size",
            "Calls",
            "Released bytes",
            "Draft bytes",
            "Change",
            "Draft smaller",
            "Short text bytes",
            "vs. short text",
        ],
        output,
        last=True,
    )


def overview():
    panel = read("panel.csv")
    holdout = read("holdout.csv")
    first, second = pairs_from(panel), pairs_from(holdout)
    assert len(first) == 40 and len(second) == 36
    for rows, path, count in (
        (panel, "../ptc/selection.csv", 8),
        (holdout, "holdout-tasks.csv", 2),
    ):
        assert Counter(r["task"] for r in rows) == {
            r["id"]: count * 2 for r in read(path) if r["split"] == "main"
        }
        assert all(int(r["row_displays"]) == 0 for r in rows)
    assert not {r["task"] for r in panel} & {r["task"] for r in holdout}
    pairs = first + second
    table(
        [
            "Sample",
            "Pairs",
            "Released pass",
            "Draft pass",
            "Released only",
            "Draft only",
            "Input",
            "Fresh input",
            "Output",
        ],
        [
            outcome(name, subset)
            for name, subset in (
                ("Five tasks, eight models", first),
                ("Held-out tasks, two models", second),
                ("All recorded pairs", pairs),
                (
                    "Both called tools",
                    [(a, b) for a, b in pairs if int(a["calls"]) and int(b["calls"])],
                ),
                ("Both passed", [(a, b) for a, b in pairs if win(a) and win(b)]),
            )
        ],
    )
    matched_sizes(panel + holdout, read("panel-sizes.csv") + read("holdout-sizes.csv"))


def main():
    if len(sys.argv) == 1:
        overview()
        return
    if len(sys.argv) not in (3, 5):
        raise SystemExit(
            "Usage: compare.py sessions.csv sizes.csv [sessions2.csv sizes2.csv]"
        )
    rows = read(sys.argv[1])
    sizes = read(sys.argv[2])
    if len(sys.argv) == 5:
        # Summarize the two models run on all tasks without counting the
        # original five tasks once for every additional panel model.
        extra = read(sys.argv[3])
        assert not {r["task"] for r in rows} & {r["task"] for r in extra}
        shared = {r["model"] for r in rows} & {r["model"] for r in extra}
        assert shared
        rows = [r for r in rows + extra if r["model"] in shared]
        sizes = [r for r in sizes + read(sys.argv[4]) if r["model"] in shared]
    pairs = pairs_from(rows)
    models = sorted({a["model"] for a, _ in pairs})
    tasks = sorted({a["task"] for a, _ in pairs})
    print(
        f"# {len(pairs)} matched pairs across {len(tasks)} tasks and {len(models)} models\n"
    )
    print(
        "Changes compare draft totals with released totals. Input includes cache reads and writes. Fresh input excludes reads and retains writes.\n"
    )
    headers = [
        "Group",
        "Pairs",
        "Released pass",
        "Draft pass",
        "Released only",
        "Draft only",
        "Input",
        "Fresh input",
        "Output",
    ]
    subsets = [outcome("All", pairs)]
    for name, subset in (
        (
            "Both called tools",
            [(a, b) for a, b in pairs if int(a["calls"]) and int(b["calls"])],
        ),
        ("Both passed", [(a, b) for a, b in pairs if win(a) and win(b)]),
        ("Both failed", [(a, b) for a, b in pairs if not win(a) and not win(b)]),
        (
            "Excluding two fare tasks",
            [(a, b) for a, b in pairs if a["task"] not in FARE_TASKS],
        ),
    ):
        if subset and len(subset) < len(pairs):
            subsets.append(outcome(name, subset))
    table(headers, subsets)
    table(
        headers,
        [
            outcome(m.split("/")[-1], [(a, b) for a, b in pairs if a["model"] == m])
            for m in models
        ],
    )
    table(
        headers,
        [outcome(t, [(a, b) for a, b in pairs if a["task"] == t]) for t in tasks],
    )
    results = []
    for label, key in (
        ("Input tokens", "input"),
        ("Excluding cache reads", "excl_reads"),
        ("Cache reads", "cache_read"),
        ("Output tokens", "output"),
        ("Code Mode cells", "cells"),
        ("Cells with multiple completed MCP calls", "multi_call_steps"),
        ("Code Mode errors", "execute_errors"),
        ("Rejected before dispatch", "blocked_arguments"),
        ("Interrupted promises", "interrupted_promises"),
        ("Interrupted without MCP reply", "interrupted_without_reply"),
        ("MCP calls", "calls"),
        ("Tool errors", "errors"),
        ("Discovery response bytes", "list_response_bytes"),
        ("Call response bytes for live trajectories", "call_response_bytes"),
    ):
        a, b = totals(pairs, key)
        results.append([label, f"{a:,}", f"{b:,}", change(a, b)])
    table(["Live totals", "Released", "Draft", "Change"], results)
    for label, key in (
        ("Input", "input"),
        ("Input excluding cache reads", "excl_reads"),
    ):
        diffs = [delta(int(a[key]), int(b[key])) for a, b in pairs]
        print(
            f"{label} fell in {sum(d < 0 for d in diffs)} of {len(diffs)} pairs. The median paired change was {statistics.median(diffs):+.1f}%.\n"
        )
    print("## Sensitivity to task selection\n")
    print(
        "Each of 20,000 bootstrap draws resamples tasks with replacement and keeps all models together for a task. This describes sensitivity to the selected tasks. It cannot estimate repeated-run variability or generalization to new models.\n"
    )
    task_resampling(pairs)
    matched_sizes(rows, sizes)


if __name__ == "__main__":
    main()
