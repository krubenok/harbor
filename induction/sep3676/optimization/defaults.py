"""One comparison of the original instructions per task and model in the main split."""

import csv
from pathlib import Path

import analyze
from run import selection

HERE = Path(__file__).parent
LEFT, RIGHT = ("legacy", "search"), ("typed", "search")
PANELS = ("pilot", "confirm", "transfer", "fresh", "complete")
FLAGS = ("timeout", "post_stop_timeout", "background_repeats", "empty_catalog")


def controls(name):
    data, views = analyze.load([HERE / f"{name}.csv"])
    assert "search" in views
    return {
        k: {side: block[side] for side in (LEFT, RIGHT)} for k, block in data.items()
    }


def sample():
    groups = {}
    services = {}
    for name in PANELS:
        panel = controls(name)
        tasks = {
            r["id"]: r["APIs"].split("+")
            for r in csv.DictReader(selection(name).splitlines())
            if r["split"] == "main"
        }
        assert panel.keys() == {(k, m) for k in tasks for m in analyze.MODELS}
        assert services.keys().isdisjoint(tasks)
        services.update(tasks)
        groups.update(panel)
    assert len(groups) == 200 and len(services) == 100
    multi = {t for t, names in services.items() if len(names) > 1}
    assert len(multi) == 23
    return groups, multi


def main():
    groups, multi = sample()
    repeat = controls("paging")
    assert repeat.keys() == controls("confirm").keys()
    extra = controls("complete")
    assert len(extra) == 100 and all(t not in multi for t, _ in extra)
    flags = {
        t
        for (t, _), block in groups.items()
        if any(row[flag] for row in block.values() for flag in FLAGS)
    }
    print("# Original Code Mode instructions on the PTC-Bench main split\n")
    print(
        "[Selection rule](plan.md#default-behavior-on-the-entire-main-split) · "
        "[Rates](README.md#api-pricing) · [Reproduction](reproduction.md)\n"
    )
    print(
        "The 400 sessions below use both models on 100 tasks with the same [task suffix](../sdk-ptc/trial.py). "
        "No extra discovery instruction, pinned signatures or row rendering. "
        "Each pair uses the first original-prompt runs on the released SDK and the draft. "
        "The input files are "
        + ", ".join(f"[{n}]({n}.csv)" for n in PANELS)
        + ". The [last 50 tasks](complete.md) were assigned after the prompt experiments. "
        "The full-split comparison is exploratory. Failed attempts contribute to cost.\n"
    )
    analyze.summary(groups, ["search"])
    samples = {
        "All": groups,
        **{
            title: {k: v for k, v in groups.items() if k[1] == model}
            for model, title in analyze.MODELS.items()
        },
        "Multi-API": {k: v for k, v in groups.items() if k[0] in multi},
        "Single-API": {k: v for k, v in groups.items() if k[0] not in multi},
        "Last 50": extra,
        "Repeat controls": {**groups, **repeat},
    }
    if flags:
        samples["No exceptions"] = {
            k: v for k, v in groups.items() if k[0] not in flags
        }
    print("## Paired changes from released to draft\n")
    print(
        "Each row is a separate view of the sample. Gains and losses count grade changes. "
        "The 95% intervals resample tasks 10,000 times, keeping both models together wherever present. "
        "They describe task mix and omit variation from running the same model again.\n"
    )
    print(
        "Repeat controls substitute [the second runs](paging.csv) on 18 multi-API tasks "
        "for the first runs on those tasks. "
        + (
            "No exceptions drops entire tasks with [trace exceptions](reproduction.md#background-jobs) in these original-prompt sessions. "
            "The affected tasks are " + ", ".join(f"`{t}`" for t in sorted(flags)) + "."
            if flags
            else ""
        )
        + "\n"
    )
    amounts, changes, sensitivity, tokens, activity = [], [], [], [], []
    for title, pairs in samples.items():
        a, b = [
            analyze.totals([block[key] for block in pairs.values()])
            for key in (LEFT, RIGHT)
        ]
        amounts.append(
            [
                title,
                len(pairs),
                a["pass"],
                b["pass"],
                f"${a['observed'] / 1e9:.5f}",
                f"${b['observed'] / 1e9:.5f}",
            ]
        )
        diff = analyze.compare(pairs, LEFT, RIGHT)
        changes.append([title, *diff[2:10]])
        sensitivity.append([title, *diff[10:]])
        count = [t["input"] + t["generated"] for t in (a, b)]
        tokens.append(
            [
                title,
                *count,
                analyze.frac(count[1], count[0]),
                analyze.frac(count[1] * a["pass"], count[0] * b["pass"])
                if a["pass"]
                else "—",
                *[
                    analyze.frac(b[key], a[key])
                    for key in ("input_cost", "read_cost", "output_cost")
                ],
            ]
        )
        activity.append([title, *analyze.sensitivity(pairs, LEFT, RIGHT)[2:]])
    analyze.table(
        ["Panel", "Pairs", "Legacy pass", "Draft pass", "Legacy USD", "Draft USD"],
        amounts,
    )
    analyze.table(
        [
            "Panel",
            "Gains/losses",
            "Pass pp",
            "95% pp",
            "Cheaper",
            "Cost",
            "95% cost %",
            "USD/pass",
            "95% USD/pass %",
        ],
        changes,
    )
    print("## Tokens and cost sensitivity\n")
    print(
        "Total tokens include cache reads, visible output and reasoning. Fresh input includes cache writes and excludes reads. "
        "Generated combines visible and reasoning tokens. Tokens/pass divides all tokens, including failed attempts, by passes. "
        "Costs reflect the observed model mix in each row.\n"
    )
    analyze.table(
        [
            "Panel",
            "Legacy tokens",
            "Draft tokens",
            "Tokens",
            "Tokens/pass",
            "Fresh USD",
            "Read USD",
            "Generated USD",
        ],
        tokens,
    )
    print(
        "Base write prices cache writes at ordinary input rates. No cache also removes read discounts. "
        "With auxiliary uses the complete recorded OpenCode session totals. "
        "The final column shows how many pairs both passed and their change in spend.\n"
    )
    analyze.table(
        [
            "Panel",
            "Input",
            "Fresh",
            "Generated",
            "Base write",
            "No cache",
            "With auxiliary",
            "Both passed (cost)",
        ],
        sensitivity,
    )
    print(
        "Leave one out removes a whole task at a time. The final four columns count only pairs where both sessions called MCP. "
        "Those pairs and the joint successes above are diagnostics selected after observing outcomes.\n"
    )
    analyze.table(
        [
            "Panel",
            "Median cost change",
            "Leave one out",
            "Both called",
            "Cost",
            "Legacy pass",
            "Draft pass",
        ],
        activity,
    )

    print("## Calls and API cost by model\n")
    print(
        "Fresh input includes writes. The cost columns give USD at the observed cache rates. "
        "MCP calls include tool errors. These simulated tools have no separate fee.\n"
    )
    calls = []
    for title in ("All", *analyze.MODELS.values()):
        for key in (LEFT, RIGHT):
            t = analyze.totals([b[key] for b in samples[title].values()])
            calls.append(
                [
                    title,
                    key[0],
                    t["calls"],
                    t["errors"],
                    t["zero"],
                    *[
                        f"${t[k] / 1e9:.6f}"
                        for k in ("input_cost", "read_cost", "output_cost", "total")
                    ],
                ]
            )
    analyze.table(
        [
            "Model",
            "SDK",
            "MCP calls",
            "Errors",
            "No MCP",
            "Fresh",
            "Read",
            "Generated",
            "With auxiliary",
        ],
        calls,
    )
    baseline, typed = [
        analyze.totals([b[key] for b in groups.values()]) for key in (LEFT, RIGHT)
    ]
    extra_calls = typed["calls"] - baseline["calls"]
    saved = baseline["observed"] - typed["observed"]
    if saved > 0 and extra_calls > 0:
        print(
            f"The draft spent ${saved / 1e9:.5f} less on inference and made {extra_calls} more calls. "
            f"A hypothetical uniform fee of ${saved / 1e6 / extra_calls:.4f} per 1,000 calls would equalize total cost. "
            "A real service can charge very different rates for each operation.\n"
        )

    print("## Sensitivity to session order\n")
    print(
        "Both sessions have the same user prompt. The earlier original-prompt run can affect the later run's cache. "
        "This diagnostic splits pairs by which revision ran first. The task and model mix can differ between rows. "
        "A difference between rows cannot by itself identify a cache effect.\n"
    )
    order = []
    for first, second in ((LEFT, RIGHT), (RIGHT, LEFT)):
        blocks = [
            b for b in groups.values() if b[first]["position"] < b[second]["position"]
        ]
        x, y = [analyze.totals([b[k] for b in blocks]) for k in (LEFT, RIGHT)]
        order.append(
            [
                first[0],
                len(blocks),
                x["pass"],
                y["pass"],
                *[
                    analyze.frac(y[name], x[name])
                    for name in ("input", "fresh", "observed", "uncached")
                ],
            ]
        )
    assert all(b[LEFT]["position"] != b[RIGHT]["position"] for b in groups.values())
    analyze.table(
        [
            "First",
            "Pairs",
            "Legacy pass",
            "Draft pass",
            "Input",
            "Fresh",
            "Cost",
            "No cache",
        ],
        order,
    )

    print(
        "See [the main findings](README.md) for the client experiments and the limitations of this comparison."
    )


if __name__ == "__main__":
    main()
