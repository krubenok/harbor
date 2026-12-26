"""Recompute inference and quality comparisons with redacted session data only."""

import csv
import itertools
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from rates import HAIKU, PRICES, TERRA, charge, price

PROTOCOLS = {"legacy": "2026-07-28", "typed": "draft-sep-3676"}
MODELS = {HAIKU: "Haiku", TERRA: "Terra"}


def load(paths):
    groups = defaultdict(dict)
    catalog = set()
    for path in paths:
        with Path(path).open(newline="") as source:
            for r in csv.DictReader(source):
                model, arm, view = r["model"], r["arm"], r["view"]
                catalog.add(view)
                p = price(model, int(r["max_context"]))
                assert int(r["max_context"]) <= PRICES[model][0]
                assert r["protocol"] == PROTOCOLS[arm]
                assert int(r["stubs"]) == (
                    int(r["catalog_entries"]) if view in ("stubs", "both") else 0
                )
                assert r["passed"] in ("True", "False")
                assert int(r["input"]) == sum(
                    int(r[k]) for k in ("input_uncached", "cache_read", "cache_write")
                )
                assert charge(p, r) == int(r["cost_nusd"])
                key = (r["task"], model)
                assert (arm, view) not in groups[key], (
                    "Duplicate session or overlapping task sets"
                )
                groups[key][arm, view] = {
                    **{
                        k: int(r[k])
                        for k in (
                            "input",
                            "output",
                            "reasoning",
                            "steps",
                            "search_calls",
                            "initial_input",
                            "search_only_chars",
                            "search_only_cells",
                            "signature_cells",
                            "calls",
                            "errors",
                            "blocked_arguments",
                            "position",
                            "execute_errors",
                            "catalog_entries",
                            "execute_text_chars",
                            "mixed_cells",
                        )
                    },
                    "pass": int(r["passed"] == "True"),
                    "fresh": int(r["input"]) - int(r["cache_read"]),
                    "generated": int(r["output"]) + int(r["reasoning"]),
                    "observed": charge(p, r),
                    "auto": charge(p, r, "auto"),
                    "uncached": charge(p, r, "uncached"),
                    "zero": int(r["calls"] == "0"),
                }
    assert groups and len(catalog) == 2
    views = [v for v in ("search", "guide", "stubs", "both") if v in catalog]
    assert len(views) == 2
    for task, _ in groups:
        for model in MODELS:
            block = groups[task, model]
            assert set(block) == set(itertools.product(PROTOCOLS, views))
            assert {r["position"] for r in block.values()} == {1, 2, 3, 4}
            assert len({r["catalog_entries"] for r in block.values()}) == 1
    return groups, views


def table(header, rows):
    lines = [header, *[[str(x) for x in row] for row in rows]]
    widths = [max(3, *map(len, values)) for values in zip(*lines, strict=True)]
    lines.insert(1, ["-" * width for width in widths])
    for line in lines:
        print(
            "| "
            + " | ".join(s.ljust(w) for s, w in zip(line, widths, strict=True))
            + " |"
        )
    print()


def totals(rows):
    return {k: sum(r[k] for r in rows) for k in rows[0]}


def frac(a, b):
    return f"{a / b - 1:+.1%}" if b else "—"


def summary(groups, views):
    counts = []
    for model, label in [(None, "Both"), *MODELS.items()]:
        subset = [
            block for (_, m), block in groups.items() if model is None or m == model
        ]
        for arm, view in itertools.product(PROTOCOLS, views):
            x = totals([b[arm, view] for b in subset])
            cost = x["observed"] / 1e9
            counts.append(
                [
                    label,
                    arm,
                    view,
                    f"{x['pass']}/{len(subset)}",
                    f"${cost:.5f}",
                    f"${cost / x['pass']:.5f}" if x["pass"] else "—",
                    x["input"],
                    x["fresh"],
                    x["output"],
                    x["reasoning"],
                    x["steps"],
                    x["search_calls"],
                    x["calls"],
                    x["zero"],
                ]
            )
    table(
        [
            "Model",
            "SDK",
            "Catalog",
            "Pass",
            "API USD",
            "USD/pass",
            "Input",
            "Fresh",
            "Visible",
            "Reason",
            "Steps",
            "Search",
            "MCP calls",
            "No MCP",
        ],
        counts,
    )


def interval(pairs):
    # Preserve the two-model pairing within each task.
    data = defaultdict(lambda: [0, 0, 0, 0])
    for (task, _), (a, b) in pairs.items():
        row = data[task]
        row[0] += a["observed"]
        row[1] += b["observed"]
        row[2] += a["pass"]
        row[3] += b["pass"]
    rng = random.Random(3676)
    items = [data[k] for k in sorted(data)]
    cost, grade = [], []
    for _ in range(10000):
        before, after, left, right = map(
            sum, zip(*rng.choices(items, k=len(items)), strict=True)
        )
        cost.append(100 * (after / before - 1))
        grade.append(100 * (right - left) / len(pairs))

    def bounds(values):
        q = statistics.quantiles(values, n=40, method="inclusive")
        return f"[{q[0]:+.1f}, {q[-1]:+.1f}]"

    return bounds(cost), bounds(grade)


def compare(groups, original, candidate):
    pairs = {k: (block[original], block[candidate]) for k, block in groups.items()}
    a, b = map(totals, zip(*pairs.values(), strict=True))
    wins = sum(y["pass"] > x["pass"] for x, y in pairs.values())
    losses = sum(y["pass"] < x["pass"] for x, y in pairs.values())
    cheaper = sum(y["observed"] < x["observed"] for x, y in pairs.values())
    both = [(x, y) for x, y in pairs.values() if x["pass"] and y["pass"]]
    ci, grades = interval(pairs)
    return [
        " ".join(original),
        " ".join(candidate),
        f"{wins}/{losses}",
        f"{100 * (wins - losses) / len(pairs):+.1f}",
        grades,
        f"{cheaper}/{len(pairs)}",
        frac(b["observed"], a["observed"]),
        ci,
        frac(b["observed"] * a["pass"], a["observed"] * b["pass"])
        if a["pass"]
        else "—",
        *[
            frac(b[k], a[k])
            for k in ("input", "fresh", "generated", "auto", "uncached")
        ],
        f"{len(both)} ({frac(sum(y['observed'] for _, y in both), sum(x['observed'] for x, _ in both))})",
    ]


def main(paths):
    groups, views = load(paths)
    summary(groups, views)
    original, draft, matched, candidate = (
        ("legacy", views[0]),
        ("typed", views[0]),
        ("legacy", views[1]),
        ("typed", views[1]),
    )
    table(
        [
            "From",
            "To",
            "Gains/losses",
            "Pass pp",
            "95% pp",
            "Cheaper",
            "Cost",
            "95% cost %",
            "USD/pass",
            "Input",
            "Fresh",
            "Generated",
            "Base write",
            "No cache",
            "Both passed (cost)",
        ],
        [
            compare(groups, x, y)
            for x, y in (
                (draft, candidate),
                (original, candidate),
                (matched, candidate),
                (original, matched),
                (original, draft),
            )
        ],
    )
    operations = []
    for key in (original, draft, matched, candidate):
        t = totals([block[key] for block in groups.values()])
        operations.append(
            [
                *key,
                t["initial_input"],
                t["search_only_chars"],
                f"{t['signature_cells']}/{t['search_only_cells']}",
                t["mixed_cells"],
                t["execute_text_chars"],
                t["execute_errors"],
                t["errors"],
                t["blocked_arguments"],
            ]
        )
    table(
        [
            "SDK",
            "Catalog",
            "Initial input",
            "Search-only chars",
            "Use .signature",
            "Mixed cells",
            "All cell chars",
            "Cell errors",
            "Tool errors",
            "Invalid inputs",
        ],
        operations,
    )


if __name__ == "__main__":
    main(sys.argv[1:])
