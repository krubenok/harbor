import csv
import sys
from pathlib import Path
from statistics import median

root = Path(__file__).parent


def load(path):
    with (root / path).open() as f:
        return list(csv.DictReader(f))


tasks = [x["id"] for x in load("selection.csv")]
new = ["grok-4.7", "mai-code-2-flash", "claude-sonnet-5.6", "gpt-6.1-sol"]
old = ["gpt-6-luna", "mai-code-2", "claude-haiku-5.5", "gpt-6.1-terra"]
rows = load(sys.argv[1] if len(sys.argv) > 1 else "all.csv")
index = {(x["model"].split("/")[-1], x["task"], x["arm"]): x for x in rows}
assert len(index) == len(rows) == 80


def pairs(models, subset=tasks):
    return [
        [index[m, t, a] for a in ["legacy", "typed"]] for m in models for t in subset
    ]


def passed(x):
    return x["passed"] == "True"


def heading():
    print(
        "| Group | Pairs | Passed | Input | Δ | Excluding cache reads | Δ | Output | Calls | Script errors |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")


def show(name, ps):
    if not ps:
        return
    fields = [name, str(len(ps))]
    for k in ["passed", "input", "excl_reads", "output", "calls", "execute_errors"]:
        a, b = [
            sum(passed(p[j]) if k == "passed" else int(p[j][k]) for p in ps)
            for j in (0, 1)
        ]
        fields.append(f"{a:,} / {b:,}")
        if k in ["input", "excl_reads"]:
            fields.append(f"{b / a - 1:+.1%}")
    print("| " + " | ".join(fields) + " |")


for title, group in [("New models", new), ("All eight models", new + old)]:
    print("##", title, "\n")
    heading()
    ps = pairs(group)
    for m in group:
        show(m, pairs([m]))
    show("All pairs", ps)
    show("Both passed", [p for p in ps if all(map(passed, p))])
    show("Excluding two fare tasks", pairs(group, tasks[2:]))
    print()
    for k in ["input", "excl_reads", "output"]:
        vals = [int(b[k]) / int(a[k]) - 1 for a, b in ps]
        print(
            f"- {k} fell in {sum(v < 0 for v in vals)}/{len(ps)} pairs. Median change {median(vals):+.1%}."
        )
    print()
    heading()
    for t in tasks:
        show(t, pairs(group, [t]))
    print()
print("## New pairs with different grades\n")
for a, b in pairs(new):
    if passed(a) != passed(b):
        win, loss = (a, b) if passed(a) else (b, a)
        print(
            "-",
            a["model"].split("/")[-1],
            a["task"],
            win["arm"],
            "passed. Failed checks",
            loss["reason"] or "see run notes",
        )
