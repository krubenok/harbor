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
                assert int(r["session_cost_nusd"]) >= int(r["cost_nusd"])
                aux = [
                    int(r["aux_" + k])
                    for k in (
                        "input_uncached",
                        "cache_read",
                        "cache_write",
                        "output",
                        "reasoning",
                    )
                ]
                assert min(aux) >= 0
                search_cells = int(r["search_only_cells"]) + int(r["mixed_cells"])
                assert 0 <= search_cells <= min(int(r["cells"]), int(r["search_calls"]))
                assert (
                    0
                    <= int(r["more_visible_cells"])
                    <= int(r["more_available_cells"])
                    <= search_cells
                )
                assert (
                    int(r["more_visible_cells"])
                    <= int(r["next_offset_cells"])
                    <= int(r["next_key_cells"])
                    <= search_cells
                )
                assert 0 <= int(r["offset_used_cells"]) <= search_cells
                assert 0 <= int(r["description_cells"]) <= search_cells
                assert 0 <= int(r["signature_cells"]) <= int(r["search_only_cells"])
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
                            "next_key_cells",
                            "next_offset_cells",
                            "more_available_cells",
                            "more_visible_cells",
                            "offset_used_cells",
                            "description_cells",
                        )
                    },
                    "pass": int(r["passed"] == "True"),
                    "fresh": int(r["input"]) - int(r["cache_read"]),
                    "generated": int(r["output"]) + int(r["reasoning"]),
                    "observed": charge(p, r),
                    "total": int(r["session_cost_nusd"]),
                    "auxiliary": sum(aux),
                    "input_cost": int(r["input_uncached"]) * p.input
                    + int(r["cache_write"]) * p.write,
                    "read_cost": int(r["cache_read"]) * p.read,
                    "output_cost": (int(r["output"]) + int(r["reasoning"])) * p.output,
                    "auto": charge(p, r, "auto"),
                    "uncached": charge(p, r, "uncached"),
                    "zero": int(r["calls"] == "0"),
                    "row_displays": int(r.get("row_displays", 0)),
                }
    assert groups and len(catalog) == 2
    views = [
        v for v in ("search", "guide", "stubs", "both", "rows", "pages") if v in catalog
    ]
    assert len(views) == 2
    arms = ("typed",) if "rows" in views else tuple(PROTOCOLS)
    for task, _ in groups:
        for model in MODELS:
            block = groups[task, model]
            assert set(block) == set(itertools.product(arms, views))
            assert {r["position"] for r in block.values()} == set(
                range(1, len(block) + 1)
            )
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
            if (arm, view) not in subset[0]:
                continue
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
            for k in ("input", "fresh", "generated", "auto", "uncached", "total")
        ],
        f"{len(both)} ({frac(sum(y['observed'] for _, y in both), sum(x['observed'] for x, _ in both))})",
    ]


def sensitivity(groups, left, right):
    # Vary the mix of tasks and check how much ordinary model stops matter.
    pairs = [(task, block[left], block[right]) for (task, _), block in groups.items()]
    shifts = []
    for omitted in {task for task, _, _ in pairs}:
        kept = [(x, y) for t, x, y in pairs if t != omitted]
        if kept:
            shifts.append(
                sum(y["observed"] for _, y in kept)
                / sum(x["observed"] for x, _ in kept)
                - 1
            )
    active = [(x, y) for _, x, y in pairs if x["calls"] and y["calls"]]
    return [
        " ".join(left),
        " ".join(right),
        f"{statistics.median(y['observed'] / x['observed'] - 1 for _, x, y in pairs):+.1%}",
        f"[{min(shifts):+.1%}, {max(shifts):+.1%}]" if shifts else "—",
        len(active),
        frac(
            sum(y["observed"] for _, y in active), sum(x["observed"] for x, _ in active)
        ),
        sum(x["pass"] for x, _ in active),
        sum(y["pass"] for _, y in active),
    ]


def main(paths):
    groups, views = load(paths)
    print("# Full Code Mode results\n")
    print(
        "[Method](plan.md) · [Pricing](README.md#api-pricing) · [Reproduction](reproduction.md)\n"
    )
    print(
        "Every attempt contributes to API cost, including failures. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.\n"
    )
    summary(groups, views)
    conditions = set(next(iter(groups.values())))
    original, draft, matched, candidate = (
        ("legacy", views[0]),
        ("typed", views[0]),
        ("legacy", views[1]),
        ("typed", views[1]),
    )
    print("## Paired changes\n")
    print(
        "Gains and losses count changed grades. Pass differences use percentage points. The intervals resample tasks with both models together. Base write charges cache writes at the ordinary input rate. No cache prices every input token at that rate.\n"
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
            "With auxiliary",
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
            if x in conditions and y in conditions
        ],
    )
    print("## Sensitivity to task mix and early stops\n")
    print(
        "The range removes one entire task at a time. The last four columns restrict the pairs to sessions where both made an MCP call. This is a diagnostic subset selected after running the models.\n"
    )
    table(
        [
            "From",
            "To",
            "Median cost change",
            "Leave one out",
            "Pairs",
            "Cost",
            "Pass before",
            "Pass after",
        ],
        [
            sensitivity(groups, base, candidate)
            for base in (draft, original, matched)
            if base in conditions
        ],
    )
    print("## Discovery and execution\n")
    print(
        "Search-only cells invoke search without other tools. Use .signature counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.\n"
    )
    operations = []
    pages = []
    prices = []
    for key in (original, draft, matched, candidate):
        if key not in conditions:
            continue
        t = totals([block[key] for block in groups.values()])
        assert t["observed"] == t["input_cost"] + t["read_cost"] + t["output_cost"]
        pages.append(
            [
                *key,
                t["search_only_cells"] + t["mixed_cells"],
                t["next_key_cells"],
                t["next_offset_cells"],
                f"{t['more_visible_cells']}/{t['more_available_cells']}"
                if t["more_available_cells"]
                else "—",
                t["offset_used_cells"],
                t["description_cells"],
            ]
        )
        prices.append(
            [
                *key,
                *(
                    f"${t[k] / 1e9:.6f}"
                    for k in ("input_cost", "read_cost", "output_cost")
                ),
                t["auxiliary"],
                f"${(t['total'] - t['observed']) / 1e9:.6f}",
                f"${t['total'] / 1e9:.6f}",
            ]
        )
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
    print("## Pagination\n")
    print(
        "A search cell can make several calls. We count cells printing a JSON `next` key, "
        "cells printing `next` with an offset, and cells where the latter was visible among those "
        "with an unfiltered gateway search and more tools available. The last two columns count cells using "
        "a positive offset and cells whose code mentions `.description`. Models can use a cursor without printing it.\n"
    )
    table(
        [
            "SDK",
            "Catalog",
            "Search cells",
            "Next key",
            "Cursor",
            "Visible when more",
            "Used offset",
            "Description",
        ],
        pages,
    )
    print("## Estimated cost breakdown\n")
    print(
        "Fresh input includes cache writes. Generated includes reasoning. Auxiliary usage is the difference between OpenCode session totals and the assistant steps. The final column includes that difference.\n"
    )
    table(
        [
            "SDK",
            "Catalog",
            "Fresh input",
            "Cache reads",
            "Generated",
            "Auxiliary tokens",
            "Auxiliary USD",
            "Session USD",
        ],
        prices,
    )
    if "rows" not in views:
        print(
            "See [the comparison key](README.md#reading-the-tables) for the display settings."
        )
    if "rows" in views:
        counts = [b[candidate]["row_displays"] for b in groups.values()]
        assert all(b[draft]["row_displays"] == 0 for b in groups.values())
        print(
            f"The renderer changed {sum(counts)} displays across {sum(bool(n) for n in counts)}/{len(counts)} sessions with the option enabled."
        )


if __name__ == "__main__":
    main(sys.argv[1:])
