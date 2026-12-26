"""Check private OpenCode traces locally, export only a fixed set of summary fields."""

import csv
import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

from rates import HAIKU, TERRA, charge, check_snapshot, price, PRICES
from records import LISTS, describe_items
from run import plan

FIELDS = """task model arm protocol passed score calls errors cells steps input input_uncached
cache_read cache_write output reasoning session_seconds execute_errors blocked_arguments
multi_call_steps catalog_entries list_response_bytes call_response_bytes execute_text_chars
interrupted_promises interrupted_without_reply""".split()


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def inspect(db, sid, row, names, view):
    # Check what reached the model. A completed tools/list alone does not prove that
    # these signatures made it into the first Code Mode catalog.
    catalog, current = db.execute(
        """select b.value, json_extract(s.current_values, '$."core/codemode"')
        from instruction_state s join instruction_blob b
        on json_extract(s.initial_values, '$."core/codemode"') = b.hash
        where s.session_id=?""",
        (sid,),
    ).fetchone()
    blocks = json.loads(catalog)["blocks"]
    row["empty_catalog"] = int(not blocks)
    if not blocks:
        # Discovery succeeded on the wire but Code Mode never exposed the tools.
        assert int(row["calls"]) == int(row["cells"]) == 0
        assert int(row["steps"]) == 1 and row["passed"] == "False" and names
    stubs = [b for b in blocks if b["_tag"] == "tool" and b["path"][0] == "gw"]
    assert {b["path"][-1] for b in stubs} == (
        names if view in ("stubs", "both") else set()
    )
    assert len(stubs) in (0, len(names))
    assert all("): Promise<" in b["text"] for b in stubs)
    assert (
        current
        and db.execute(
            "select value from instruction_blob where hash=?", (current,)
        ).fetchone()[0]
        == catalog
    )
    row["stubs"] = len(stubs)
    row["stub_chars"] = sum(len(b["text"]) + 1 for b in stubs)
    assert row["stub_chars"] <= 12288
    step_total = 0
    contexts = []
    for (data,) in db.execute(
        "select data from session_message where type='assistant' and session_id=? order by seq",
        (sid,),
    ):
        step = json.loads(data)
        if not step.get("tokens"):
            assert row["timeout"] and not step.get("finish") and not step.get("cost")
            continue
        t = step["tokens"]
        context = t["input"] + t["cache"]["read"] + t["cache"]["write"]
        contexts.append(context)
        bill = charge(
            price(row["model"], context),
            {
                "input_uncached": t["input"],
                "cache_read": t["cache"]["read"],
                "cache_write": t["cache"]["write"],
                "reasoning": t["reasoning"],
                "output": t["output"],
            },
        )
        assert abs(step["cost"] * 1e9 - bill) < 0.5
        step_total += bill
    assert len(contexts) == int(row["steps"]) and sum(contexts) == int(row["input"])
    row["initial_input"] = contexts[0]
    row["max_context"] = max(contexts)
    # Totals can be recomputed from the public session rows only below the first price tier.
    assert max(contexts) <= PRICES[row["model"]][0]
    assert step_total == charge(price(row["model"], 0), row)
    row["cost_nusd"] = step_total
    # A separate small request (e.g. title generation) can contribute to the
    # session even though it is absent from the main assistant steps.
    *counters, session_usd = db.execute(
        """select tokens_input, tokens_cache_read, tokens_cache_write,
        tokens_output, tokens_reasoning, cost from session_v2 where id=?""",
        (sid,),
    ).fetchone()
    for field, total in zip(
        ("input_uncached", "cache_read", "cache_write", "output", "reasoning"),
        counters,
        strict=True,
    ):
        assert total >= int(row[field])
        row["aux_" + field] = total - int(row[field])
    row["session_cost_nusd"] = round(session_usd * 1e9)
    assert row["session_cost_nusd"] >= step_total
    assert not db.execute(
        "select 1 from session_v2 where parent_id=? limit 1", (sid,)
    ).fetchone()
    searches = chars = mixed = only = signature = 0
    next_key = visible = more = shown = offsets = descriptions = 0
    for (data,) in db.execute(
        "select data from session_part where type='tool' and session_id=?", (sid,)
    ):
        state = json.loads(data)["state"]
        calls = state.get("metadata", {}).get("toolCalls", [])
        tools = [item["tool"] for item in calls]
        searches += tools.count("search")
        if "search" not in tools:
            continue
        code = state.get("input", {}).get("code", "")
        text = "".join(
            c["text"] for c in state.get("content", []) if c["type"] == "text"
        )
        inputs = [
            item.get("input", {})
            for item in calls
            if item["tool"] == "search" and item["status"] == "completed"
        ]
        # Only infer that results remain when the query covers the known namespace.
        # Count printed JSON keys, not whether the model actually used a cursor.
        another = any(
            i.get("namespace") in ("gw", "tools.gw")
            and not i.get("query", "").strip()
            and i.get("offset", 0) + i.get("limit", 10) < len(names)
            for i in inputs
        )
        cursor = bool(re.search(r'"next"\s*:\s*\{\s*"offset"\s*:', text))
        more += int(another)
        shown += int(another and cursor)
        visible += int(cursor)
        next_key += int('"next"' in text)
        offsets += int(any(i.get("offset", 0) > 0 for i in inputs))
        descriptions += int(".description" in code)
        if set(tools) == {"search"}:
            only += 1
            signature += int(".signature" in code)
            chars += len(text)
        else:
            mixed += 1
    row.update(
        search_calls=searches,
        search_only_chars=chars,
        search_only_cells=only,
        signature_cells=signature,
        mixed_cells=mixed,
        next_key_cells=next_key,
        next_offset_cells=visible,
        more_available_cells=more,
        more_visible_cells=shown,
        offset_used_cells=offsets,
        description_cells=descriptions,
    )
    return catalog


def display(db, sid, run, count):
    cells = []
    if count:
        for (raw,) in db.execute(
            "select data from session_part where type='tool' and session_id=?", (sid,)
        ):
            state = json.loads(raw)["state"]
            text = "".join(
                c["text"] for c in state.get("content", []) if c["type"] == "text"
            )
            if text.startswith("Display only: {columns,rows}"):
                cells.append(
                    {
                        "text": text,
                        "calls": [
                            t
                            for t in state["metadata"]["toolCalls"]
                            if t["status"] == "completed"
                            and t["tool"].startswith("gw.")
                        ],
                    }
                )
    assert len(cells) == count
    if not cells:
        return dict(
            row_displays=0,
            table_arrays=0,
            table_records=0,
            ordinary_bytes=0,
            compact_bytes=0,
        )
    check = subprocess.run(
        [
            "bun",
            str(Path(__file__).with_name("rows.mjs")),
            str(run.with_suffix(".private")),
        ],
        input=json.dumps(cells),
        text=True,
        capture_output=True,
        check=True,
    )
    info = json.loads(check.stdout)
    assert info["arrays"] >= count and info["records"] >= 3 * info["arrays"]
    assert 0 < info["compact"] < info["ordinary"]
    return dict(
        row_displays=count,
        table_arrays=info["arrays"],
        table_records=info["records"],
        ordinary_bytes=info["ordinary"],
        compact_bytes=info["compact"],
    )


def signatures(directory):
    # Reconstruct both versions of search output from the actual server catalog.
    files = sorted(directory.resolve().glob("expanded/runs/*-6-typed.private"))
    data = subprocess.run(
        ["bun", "-", "--signatures", *files],
        cwd="opencode/packages/core",
        input=Path(__file__).with_name("discovery.mjs").read_text(),
        text=True,
        capture_output=True,
        check=True,
    )
    return {x["task"]: x for x in map(json.loads, data.stdout.splitlines())}


def visible(db, sid, expected, other):
    assert expected.keys() == other.keys()
    affected = {k for k in expected if expected[k] != other[k]}
    assert affected
    shown = set()
    for (raw,) in db.execute(
        "select data from session_part where type='tool' and session_id=?", (sid,)
    ):
        state = json.loads(raw)["state"]
        if not any(
            t["tool"] == "search"
            for t in state.get("metadata", {}).get("toolCalls", [])
        ):
            continue
        text = "".join(
            p["text"] for p in state.get("content", []) if p["type"] == "text"
        )
        for key in affected:
            sig = expected[key]
            if sig in text or json.dumps(sig, ensure_ascii=False)[1:-1] in text:
                shown.add(key)
    return len(affected), len(shown)


def audit_items(baseline, run, view):
    """Check the only intended change against the ordinary server on this task."""
    with baseline.open() as f:
        base = json.loads(f.readline())["catalog"]
    with run.with_suffix(".private").open() as f:
        offered = json.loads(f.readline())["catalog"]
        if view == "search":
            assert offered == base
        else:
            assert view == "items"
        changed = describe_items({t["name"]: t for t in base})
        if view == "items":
            assert offered == base
        lists = {
            f"{service}-{method}": (field, f"{service}-{detail}")
            for service, field, detail, methods in LISTS
            for method in methods
        }
        seen = {name: set() for _, name in lists.values()}
        items = completed = matches = 0
        # Gateway snapshots are in simulator order, including concurrent calls.
        # Equal responses alone do not establish that a call could be skipped.
        for line in f:
            name, _, result = json.loads(line)
            if name in lists:
                field, detail = lists[name]
                items += len(result[field])
                seen[detail].update(
                    json.dumps(r, sort_keys=True) for r in result[field]
                )
            elif name in seen:
                completed += 1
                matches += json.dumps(result, sort_keys=True) in seen[name]
    attempts = json.loads(run.with_suffix(".calls").read_text())
    assert completed == sum(name in seen and not error for name, error, _ in attempts)
    return dict(
        changed_tools=changed,
        list_attempts=sum(name in lists for name, _, _ in attempts),
        detail_attempts=sum(name in seen for name, _, _ in attempts),
        listed_records=items,
        completed_details=completed,
        matching_details=matches,
    )


def export(label):
    check_snapshot(Path("opencode/packages/core/src/models-dev/snapshot.txt"))
    db = sqlite3.connect(
        "file:home/.local/share/opencode/opencode-local.db?mode=ro", uri=True
    )
    jobs = list(plan(label))
    results = {}
    directories = {job[-1] for job in jobs}
    for directory in directories:
        records = read(directory / "expanded/verified.csv")
        assert len(records) * len(directories) == len(jobs)
        for r in records:
            results[directory, r["task"], r["model"], r["arm"]] = r
    signatures_by_view = {}
    if label == "records":
        signatures_by_view = {
            view: signatures(Path(f"op-records-{view}")) for view in ("search", "items")
        }
    sessions, catalogs, prompts, rows = set(), {}, {}, []
    previous = {}
    for _, task, m, order, view, arm, directory in jobs:
        model = {6: HAIKU, 7: TERRA}[m]
        record = results.pop((directory, task, model, arm))
        assert record["shared_displays"] == record["complexity_steps"] == "0"
        assert view == "rows" or record["row_displays"] == "0"
        row: dict[str, str | int] = {name: record[name] for name in FIELDS}
        row.update(
            view=view,
            position=order + 1,
            background_repeats=int(record.get("background_repeats", 0)),
            timeout=int(record.get("cutoff") == "wall_timeout"),
            post_stop_timeout=int(record.get("cutoff") == "post_stop_timeout"),
        )
        run = directory / "expanded/runs" / f"{task}-{m}-{arm}"
        sid = json.loads(run.with_suffix(".json").read_text())["session"]
        if label == "records":
            baseline = (
                Path("op-records-search/expanded/runs") / f"{task}-6-legacy.private"
            )
            row.update(audit_items(baseline, run, view))
            other = "search" if view == "items" else "items"
            changed, count = visible(
                db,
                sid,
                signatures_by_view[view][task][arm],
                signatures_by_view[other][task][arm],
            )
            assert changed == row["changed_tools"]
            row["visible_tools"] = count
            original = signatures_by_view["search"][task][arm]
            expanded = signatures_by_view["items"][task][arm]
            row["signature_delta_chars"] = sum(
                len(expanded[key]) - len(original[key]) for key in original
            )
        if label == "display":
            row.update(display(db, sid, run, int(record["row_displays"])))
        assert sid not in sessions
        sessions.add(sid)
        # One identical user prompt across every arm, view and model for this task.
        [(prompt,)] = db.execute(
            """select json_extract(data,'$.text') from session_message
               where session_id=? and type='user'""",
            (sid,),
        ).fetchall()
        assert prompt and prompt == prompts.setdefault(task, prompt)
        start, end = db.execute(
            "select time_created, time_idle from session_v2 where id=?", (sid,)
        ).fetchone()
        if row["timeout"] or row["post_stop_timeout"]:
            end = int(run.with_suffix(".wire").stat().st_mtime * 1000)
        assert previous.get((task, model), 0) <= start <= end
        previous[task, model] = end
        with run.with_suffix(".private").open() as f:
            names = {t["name"] for t in json.loads(f.readline())["catalog"]}
        assert len(names) == int(row["catalog_entries"])
        catalog = inspect(db, sid, row, names, view)
        if not row["empty_catalog"]:
            assert catalog == catalogs.setdefault(
                (task, view in ("both", "stubs")), catalog
            )
        rows.append(row)
    assert set(catalogs) == {(r["task"], r["view"] in ("both", "stubs")) for r in rows}
    assert not results and len(rows) == len(jobs)
    db.close()
    return rows


if __name__ == "__main__":
    label = sys.argv[1]
    entries = export(label)
    output = csv.DictWriter(
        sys.stdout, fieldnames=list(entries[0]), lineterminator="\n"
    )
    output.writeheader()
    output.writerows(entries)
