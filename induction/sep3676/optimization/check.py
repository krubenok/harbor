"""Verify the public reports and assignments without model access or raw traces."""

import contextlib
import csv
import io
import statistics
import sys
from collections import Counter
from pathlib import Path

import analyze
import defaults
from rates import HAIKU, TERRA
from records import LISTS
from run import STUDIES, plan

HERE = Path(__file__).parent
MODELS = {6: HAIKU, 7: TERRA}


def rows(name):
    with (HERE / f"{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def report(output, *inputs):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        analyze.main([HERE / f"{name}.csv" for name in inputs])
    assert buffer.getvalue() == (HERE / f"{output}.md").read_text(), output


def repeats():
    """Describe variation under unchanged settings. Reuse existing sessions only."""

    def sample(name, arm, view):
        return {
            (r["task"], r["model"]): (r["passed"] == "True", int(r["cost_nusd"]))
            for r in rows(name)
            if r["arm"] == arm and r["view"] == view
        }

    results = []
    for arm, view, followup in (
        ("legacy", "search", "paging"),
        ("typed", "search", "paging"),
        ("typed", "guide", "display"),
    ):
        a, b = sample("confirm", arm, view), sample(followup, arm, view)
        assert a.keys() == b.keys() and len(a) == 36
        results.append(
            [
                arm,
                view,
                followup,
                sum(p for p, _ in a.values()),
                sum(p for p, _ in b.values()),
                sum(a[k][0] != b[k][0] for k in a),
                analyze.frac(
                    sum(c for _, c in b.values()), sum(c for _, c in a.values())
                ),
                f"{statistics.median(abs(b[k][1] / a[k][1] - 1) for k in a):.1%}",
            ]
        )
    analyze.table(
        [
            "SDK",
            "Catalog",
            "Repeat",
            "First pass",
            "Repeat pass",
            "Changed grades",
            "Total cost",
            "Median absolute cost change",
        ],
        results,
    )


def cell_sizes(cells, labels=defaults.PANELS):
    """Reconcile the public cell-size ledger with each session's own CLI counters."""
    sessions = {
        (r["task"], r["model"], r["arm"]): r
        for name in labels
        for r in rows(name)
        if r["view"] == "search"
    }
    ids = set()
    seen, counts = Counter(), Counter()
    for c in cells:
        key = c["task"], c["model"], c["arm"]
        session = sessions[key]
        index = int(c["cell"])
        assert 0 < index <= int(session["cells"]) and (key, index) not in ids
        ids.add((key, index))
        assert c["mixed"] in ("0", "1") and c["variable"] in ("0", "1")
        assert int(c["value_bytes"]) >= 0
        assert (int(c["value_bytes"]) == 0) == (c["variable"] == "1")
        assert int(c["calls"]) >= 2 and int(c["display_bytes"]) >= 0
        seen[key] += 1
        counts[key] += int(c["calls"])
    for key, session in sessions.items():
        assert seen[key] == int(session["multi_call_steps"])
        assert counts[key] <= int(session["calls"]) - int(session["errors"])
    eligible = [c for c in cells if c["mixed"] == c["variable"] == "0"]
    print(
        f"Matched {len(eligible)}/{len(cells)} multi-call cells without mixed calls or ambiguous sizes.\n"
    )
    summary = []
    for name, start, end in [
        ("All", 2, None),
        ("2–9", 2, 10),
        ("10–99", 10, 100),
        ("100+", 100, None),
    ]:
        for arm in analyze.PROTOCOLS:
            group = [
                r
                for r in eligible
                if r["arm"] == arm
                and int(r["calls"]) >= start
                and (end is None or int(r["calls"]) < end)
            ]
            summary.append(
                [
                    arm,
                    name,
                    len(group),
                    *[
                        sum(int(r[k]) for r in group)
                        for k in ("calls", "value_bytes", "display_bytes")
                    ],
                ]
            )
    analyze.table(
        ["SDK", "Calls/cell", "Cells", "Calls", "Native bytes", "Cell text bytes"],
        summary,
    )


def check(labels):
    coverage = {}
    catalogs = {}
    signature_sizes = {}
    affected = {
        r["id"]: sum(
            len(methods)
            for service, _, _, methods in LISTS
            if service.replace("_", "") in {s.lower() for s in r["APIs"].split("+")}
        )
        for r in rows("records-tasks")
    }
    expenses = Counter()
    for label in labels:
        data = rows(label)
        for job, row in zip(plan(label, offline=True), data, strict=True):
            _, task, model, i, view, arm, _ = job
            assert (task, MODELS[model], i + 1, view, arm) == (
                row["task"],
                row["model"],
                int(row["position"]),
                row["view"],
                row["arm"],
            )
            expenses.update(sessions=1)
            expenses.update(
                {
                    field: int(row[field])
                    for field in (
                        "calls",
                        "errors",
                        "cost_nusd",
                        "session_cost_nusd",
                        "input",
                        "output",
                        "reasoning",
                        "cache_read",
                    )
                }
            )
            tools = int(row["catalog_entries"])
            assert tools == catalogs.setdefault(task, tools)
            assert int(row["errors"]) <= int(row["calls"])
            assert view == "rows" or int(row.get("row_displays", 0)) == 0
            if label == "records":
                assert int(row["changed_tools"]) == affected[task] > 0
                size = int(row["signature_delta_chars"])
                assert size > 0 and size == signature_sizes.setdefault(
                    (arm, int(row["changed_tools"])), size
                )
        report(label, label)
        for view in STUDIES[label][1]:
            selected = [r for r in data if r["view"] == view]
            coverage[label, view] = (
                len(selected),
                sum(int(r["calls"]) - int(r["errors"]) for r in selected),
            )
            print(label, view, *coverage[label, view], "sessions and successful calls")
    print(
        f"{expenses['sessions']} sessions, {expenses['calls']} MCP calls, {expenses['errors']} tool errors, "
        f"{expenses['input']} input tokens including {expenses['cache_read']} cache reads, "
        f"{expenses['output'] + expenses['reasoning']} generated. "
        f"Task steps ${expenses['cost_nusd'] / 1e9:.5f}, including auxiliary usage ${expenses['session_cost_nusd'] / 1e9:.5f}."
    )
    if signature_sizes:
        print(
            "Additional characters for one copy of all affected callable signatures.\n"
        )
        details = []
        for key in analyze.PROTOCOLS:
            events, tracks, both = [signature_sizes[key, n] for n in (2, 4, 6)]
            assert events + tracks == both and events % 2 == tracks % 4 == 0
            details.append([key, events // 2, tracks // 4, both])
        analyze.table(["SDK", "Per event list", "Per track list", "All six"], details)
    if set(labels) != set(STUDIES):
        return
    for label, groups in [
        ("pooled", ("confirm", "transfer")),
        ("revised", ("paging", "fresh")),
    ]:
        report(label, *groups)
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        defaults.main()
    assert buffer.getvalue() == (HERE / "defaults.md").read_text()
    assert len(catalogs) == 100
    sizes = rows("fidelity")
    assert len(sizes) == len(coverage)
    for row in sizes:
        count, values = coverage.pop((row["group"], row["view"]))
        assert count == int(row["sessions"])
        assert (
            values
            == int(row["values"])
            == sum(
                int(row[k])
                for k in ("object", "array", "string", "number", "boolean", "null")
            )
        )
        assert (
            0
            < int(row["value_bytes"])
            < min(int(row[k]) for k in ("released_bytes", "draft_bytes", "short_bytes"))
        )
    discovery = rows("discovery")
    for item in discovery:
        tools = catalogs.pop(item["task"])
        assert tools == int(item["tools"])
        assert (tools + 9) // 10 == int(item["pages"])
    assert not catalogs and not coverage
    print("All assignments, counts and reports match.")
    original = [
        r for r in sizes if r["group"] in defaults.PANELS and r["view"] == "search"
    ]
    assert sum(int(r["sessions"]) for r in original) == 400
    for title, data in [
        ("Successful response bytes", sizes),
        ("Original comparison", original),
        ("Catalog bytes", discovery),
    ]:
        print(title)
        print(
            {
                k: sum(int(r[k]) for r in data)
                for k in data[0]
                if k not in ("group", "view", "task")
            }
        )
    repeats()
    cell_sizes(rows("cells"))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks require Python assertions")
    check(sys.argv[1:] or list(STUDIES))
