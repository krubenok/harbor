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
                score = float(r["score"])
                assert 0 <= score <= 1
                assert (r["passed"] == "True") == (score == 1)
                displays = int(r.get("row_displays", 0))
                assert view == "rows" or not displays
                if displays:
                    assert (
                        0
                        < displays
                        <= int(r["table_arrays"])
                        <= int(r["table_records"]) // 3
                    )
                    assert 0 < int(r["compact_bytes"]) < int(r["ordinary_bytes"])
                else:
                    assert not any(
                        int(r.get(k, 0))
                        for k in (
                            "table_arrays",
                            "table_records",
                            "ordinary_bytes",
                            "compact_bytes",
                        )
                    )
                assert int(r["input"]) == sum(
                    int(r[k]) for k in ("input_uncached", "cache_read", "cache_write")
                )
                assert charge(p, r) == int(r["cost_nusd"])
                assert int(r["session_cost_nusd"]) >= int(r["cost_nusd"])
                aux = {
                    k: int(r["aux_" + k])
                    for k in (
                        "input_uncached",
                        "cache_read",
                        "cache_write",
                        "output",
                        "reasoning",
                    )
                }
                assert min(aux.values()) >= 0
                # The session store can omit the auxiliary model identifier.
                # Verify that the counters explain the entire recorded remainder
                # at the observed rate without inferring the source of a request.
                residual = int(r["session_cost_nusd"]) - int(r["cost_nusd"])
                assert residual == charge(price(HAIKU, 0), aux), (
                    "Unrecognized auxiliary rate. Inspect recorded session costs."
                )
                assert int(r["empty_catalog"]) in (0, 1)
                if int(r["empty_catalog"]):
                    assert (
                        int(r["calls"]) == int(r["cells"]) == 0
                        and r["passed"] == "False"
                        and r["steps"] == "1"
                    )
                assert int(r["timeout"]) in (0, 1) and int(r["post_stop_timeout"]) in (
                    0,
                    1,
                )
                assert int(r["timeout"]) + int(r["post_stop_timeout"]) <= 1
                assert not int(r["timeout"]) or r["passed"] == "False"
                assert (
                    0
                    <= int(r["background_repeats"])
                    <= int(r["calls"]) - int(r["errors"])
                )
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
                            "timeout",
                            "post_stop_timeout",
                            "background_repeats",
                            "empty_catalog",
                        )
                    },
                    "pass": int(r["passed"] == "True"),
                    "score": score,
                    "fresh": int(r["input"]) - int(r["cache_read"]),
                    "generated": int(r["output"]) + int(r["reasoning"]),
                    "observed": charge(p, r),
                    "total": int(r["session_cost_nusd"]),
                    "auxiliary": sum(aux.values()),
                    "input_cost": int(r["input_uncached"]) * p.input
                    + int(r["cache_write"]) * p.write,
                    "read_cost": int(r["cache_read"]) * p.read,
                    "output_cost": (int(r["output"]) + int(r["reasoning"])) * p.output,
                    "auto": charge(p, r, "auto"),
                    "uncached": charge(p, r, "uncached"),
                    "zero": int(r["calls"] == "0"),
                    **{
                        k: int(r.get(k, 0))
                        for k in (
                            "row_displays",
                            "table_arrays",
                            "table_records",
                            "ordinary_bytes",
                            "compact_bytes",
                            "changed_tools",
                            "visible_tools",
                            "list_attempts",
                            "detail_attempts",
                            "listed_records",
                            "completed_details",
                            "matching_details",
                        )
                    },
                }
    assert groups and (len(catalog) == 2 or catalog == {"search"})
    views = [
        v
        for v in ("search", "guide", "stubs", "both", "rows", "pages", "items")
        if v in catalog
    ]
    assert len(views) == len(catalog)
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
                    f"{x['score'] / len(subset):.3f}",
                ]
            )
    table(
        [
            "Model",
            "SDK",
            "Catalog",
            "Pass",
            "Mean score",
            "API USD",
            "USD/pass",
            "Input",
            "Fresh",
            "Generated",
        ],
        [r[:4] + [r[14]] + r[4:8] + [r[8] + r[9]] for r in counts],
    )
    return counts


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
    cost, grade, per_pass = [], [], []
    for _ in range(10000):
        before, after, left, right = map(
            sum, zip(*rng.choices(items, k=len(items)), strict=True)
        )
        cost.append(100 * (after / before - 1))
        grade.append(100 * (right - left) / len(pairs))
        if left and right:
            per_pass.append(100 * (after * left / (before * right) - 1))

    def bounds(values):
        q = statistics.quantiles(values, n=40, method="inclusive")
        return f"[{q[0]:+.1f}, {q[-1]:+.1f}]"

    return (
        bounds(cost),
        bounds(grade),
        bounds(per_pass) if len(per_pass) == len(cost) else "—",
    )


def compare(groups, original, candidate):
    pairs = {k: (block[original], block[candidate]) for k, block in groups.items()}
    a, b = map(totals, zip(*pairs.values(), strict=True))
    wins = sum(y["pass"] > x["pass"] for x, y in pairs.values())
    losses = sum(y["pass"] < x["pass"] for x, y in pairs.values())
    cheaper = sum(y["observed"] < x["observed"] for x, y in pairs.values())
    both = [(x, y) for x, y in pairs.values() if x["pass"] and y["pass"]]
    ci, grades, per_pass = interval(pairs)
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
        per_pass,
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
        "Every attempt contributes to API cost, including failures. Mean score averages the per-session verifier scores. Fresh input excludes cache reads. Generated tokens include visible output and reasoning. A dash indicates an undefined ratio.\n"
    )
    counts = summary(groups, views)
    conditions = set(next(iter(groups.values())))
    ordered = [
        (arm, view) for view in views for arm in PROTOCOLS if (arm, view) in conditions
    ]
    original, draft = ("legacy", views[0]), ("typed", views[0])
    candidate = ("typed", views[-1])
    contrasts = [(original, draft)]
    if len(views) == 2:
        matched = ("legacy", views[1])
        contrasts = [
            (draft, candidate),
            (original, candidate),
            (matched, candidate),
            (original, matched),
            *contrasts,
        ]
    comparison = [
        compare(groups, x, y)
        for x, y in contrasts
        if x in conditions and y in conditions
    ]
    print("## Paired changes\n")
    print(
        "Gains and losses count changed grades. Pass differences use percentage points. "
        "Intervals resample tasks with both models together. The cost per pass interval is omitted "
        "if any draw has no passes in either condition.\n"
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
            "95% USD/pass %",
        ],
        [r[:10] for r in comparison],
    )
    print("## Token changes and pricing assumptions\n")
    print(
        "Base write charges cache writes at the ordinary input rate. No cache prices every input token "
        "at that rate. The last column counts pairs where both passed and shows their cost change.\n"
    )
    table(
        [
            "From",
            "To",
            "Input",
            "Fresh",
            "Generated",
            "Base write",
            "No cache",
            "With auxiliary",
            "Both passed (cost)",
        ],
        [r[:2] + r[10:] for r in comparison],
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
            for base, target in contrasts
            if base in conditions and target == candidate
        ],
    )
    flagged = {
        task
        for (task, _), block in groups.items()
        if any(
            r["timeout"]
            or r["post_stop_timeout"]
            or r["background_repeats"]
            or r["empty_catalog"]
            for r in block.values()
        )
    }
    if flagged:
        print("## Sensitivity to incomplete client traces\n")
        print(
            "The main totals include every attempt. This diagnostic removes whole tasks with "
            "an empty catalog, [background repeats or cutoffs](reproduction.md#background-jobs), across both models. "
            "It measures how much the comparisons depend on these traces.\n"
        )
        print(
            "Affected tasks include "
            + ", ".join(f"`{task}`" for task in sorted(flagged))
            + ".\n"
        )
        clean = {k: block for k, block in groups.items() if k[0] not in flagged}
        counts_by_condition = []
        for key in ordered:
            overall = totals([block[key] for block in groups.values()])
            other = totals([block[key] for block in clean.values()]) if clean else {}
            counts_by_condition.append(
                [
                    *key,
                    overall["empty_catalog"],
                    overall["background_repeats"],
                    overall["timeout"],
                    overall["post_stop_timeout"],
                    f"{other['pass']}/{len(clean)}" if other else "—",
                    f"${other['observed'] / 1e9:.5f}" if other else "—",
                ]
            )
        table(
            [
                "SDK",
                "Catalog",
                "Empty catalog",
                "Repeats",
                "Timeout",
                "Timeout after stop",
                "Other tasks pass",
                "Other tasks USD",
            ],
            counts_by_condition,
        )
    print("## Model output and tool use\n")
    table(
        [
            "Model",
            "SDK",
            "Catalog",
            "Visible",
            "Reasoning",
            "Steps",
            "Search",
            "MCP calls",
            "No MCP",
        ],
        [r[:3] + r[8:14] for r in counts],
    )
    print("## Discovery and execution\n")
    print(
        "Search-only cells invoke search without other tools. Use `.signature` counts these cells whose code contains that property access. Mixed cells also call other tools. Character counts describe displays and are excluded from price calculations.\n"
    )
    operations = []
    pages = []
    prices = []
    for key in ordered:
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
    if "items" in views:
        print("## Item declarations and detail calls\n")
        print(
            "Only the server declaration changes. Each record count is the number of returned items across successful calls "
            "to the six affected methods. The call columns include failed attempts. Search includes every ordinary control. "
            "Printed type counts sessions that displayed at least one complete affected signature from the assigned catalog in a search cell. It can miss a partial or reformatted signature. Every assigned session enters the estimates.\n"
        )
        calls = []
        for key in ordered:
            values = [b[key] for b in groups.values()]
            aggregate = totals(values)
            assert all(
                r["changed_tools"] in (2, 4, 6)
                and 0 <= r["visible_tools"] <= r["changed_tools"]
                and 0
                <= r["matching_details"]
                <= r["completed_details"]
                <= r["detail_attempts"]
                and 0 <= r["list_attempts"] <= r["calls"] - r["detail_attempts"]
                and r["detail_attempts"] - r["completed_details"] <= r["errors"]
                and (not r["listed_records"] or r["list_attempts"])
                and (not r["matching_details"] or r["listed_records"])
                for r in values
            )
            calls.append(
                [
                    *key,
                    sum(r["visible_tools"] > 0 for r in values),
                    sum(r["list_attempts"] > 0 for r in values),
                    aggregate["list_attempts"],
                    aggregate["listed_records"],
                    sum(r["detail_attempts"] > 0 for r in values),
                    aggregate["detail_attempts"],
                    aggregate["completed_details"],
                    aggregate["matching_details"],
                    aggregate["calls"],
                    aggregate["errors"],
                ]
            )
        table(
            [
                "SDK",
                "Catalog",
                "Printed type",
                "Used lists",
                "List calls",
                "Items",
                "Used details",
                "Detail calls",
                "Completed",
                "Matched",
                "MCP calls",
                "Errors",
            ],
            calls,
        )
        print(
            "Completed counts successful detail lookups. Matched counts those with an entire result identical to an item "
            "the same service had listed earlier in simulator order. This secondary check measures repeated data. "
            "Calls can overlap, and an agent may have good reason to verify that a record is still current.\n"
        )
        print("## Results by advertised service\n")
        print(
            "This secondary breakdown uses the services in each catalog, regardless of whether the model "
            "called them. Each arrow runs from ordinary to more specific item declarations with the protocol held fixed. "
            "Fewer/more counts pairs that used fewer or more detail calls with specific item types. "
            "A single loop can account for hundreds of calls. Each task contributes one pair per model.\n"
        )
        sections = []
        for n, service in ((2, "Calendar"), (4, "Tracks"), (6, "Both")):
            subset = [b for b in groups.values() if b[draft]["changed_tools"] == n]
            if not subset:
                continue
            assert all(r["changed_tools"] == n for b in subset for r in b.values())
            for arm in PROTOCOLS:
                x, y = [totals([b[arm, v] for b in subset]) for v in views]
                changes = [
                    b[arm, "items"]["detail_attempts"]
                    - b[arm, "search"]["detail_attempts"]
                    for b in subset
                ]
                sections.append(
                    [
                        service,
                        arm,
                        len(subset),
                        *[
                            f"{x[k]} → {y[k]}"
                            for k in (
                                "pass",
                                "list_attempts",
                                "detail_attempts",
                                "calls",
                            )
                        ],
                        f"{sum(d < 0 for d in changes)}/{sum(d > 0 for d in changes)}",
                        frac(y["observed"], x["observed"]),
                        frac(y["observed"] * x["pass"], x["observed"] * y["pass"])
                        if x["pass"]
                        else "—",
                    ]
                )
        table(
            [
                "Services",
                "SDK",
                "Pairs",
                "Pass",
                "List calls",
                "Detail calls",
                "MCP calls",
                "Fewer/more",
                "Cost",
                "USD/pass",
            ],
            sections,
        )
    if "rows" not in views:
        print(
            "See [the comparison key](README.md#reading-the-tables) for the display settings."
        )
    if "rows" in views:
        enabled = [b[candidate] for b in groups.values()]
        sizes = totals(enabled)
        affected = sum(bool(r["row_displays"]) for r in enabled)
        print("## Compact displays\n")
        print(
            f"The renderer changed {sizes['row_displays']} displays across {affected}/{len(enabled)} sessions with the option enabled. "
            "The main comparison includes them all.\n"
        )
        changed = [
            b for b in groups.values() if b[candidate]["pass"] != b[draft]["pass"]
        ]
        untouched = sum(not b[candidate]["row_displays"] for b in changed)
        print(
            f"Of {len(changed)} changed grades, {untouched} occurred in pairs where the treatment never rendered a table. "
            "This breakdown uses outcomes observed after assignment.\n"
        )
        if affected:
            print(
                f"The [display replay](rows.mjs) recovered {sizes['table_arrays']} complete arrays containing "
                f"{sizes['table_records']:,} records and reproduced every compact display from matching SDK calls. "
                f"The same emitted values used {sizes['ordinary_bytes']:,} bytes as ordinary JSON and {sizes['compact_bytes']:,} bytes "
                f"with the table legend ({frac(sizes['compact_bytes'], sizes['ordinary_bytes'])}). "
                "These sizes describe only the affected displays. The measured model costs above cover the complete sessions."
            )


if __name__ == "__main__":
    main(sys.argv[1:])
