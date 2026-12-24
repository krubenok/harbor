"""Reduce the pilot's mixed log to public metrics, with no raw model or tool data."""

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path


def summarize(path):
    events = [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.startswith("{")
    ]
    grades = [e for e in events if "passed" in e]
    counts = [e for e in events if "typed_lists" in e]
    if len(grades) != 1 or len(counts) != 1:
        raise ValueError(f"{path}: expected one graded run")
    grade, count = grades[0], counts[0]
    protocol = grade["protocol"]
    other = "legacy" if protocol == "typed" else "typed"
    calls = [e["mcp_tool"] for e in events if "mcp_tool" in e]
    if (
        not calls
        or len(calls) != count[protocol + "_calls"]
        or not count[protocol + "_lists"]
        or count[other + "_lists"]
        or count[other + "_calls"]
    ):
        raise ValueError(f"{path}: mixed or missing MCP traffic")
    tools = [e for e in events if "tool" in e]
    modes = {
        "code" if e["tool"] == "execute" else "direct"
        for e in tools
        if e["tool"] == "execute" or e["tool"].startswith("gw_")
    }
    if modes != {grade["mode"]}:
        raise ValueError(f"{path}: unexpected agent tool path")
    steps = [e["tokens"] for e in events if "tokens" in e]
    if not steps or not all(isinstance(s, dict) for s in steps):
        raise ValueError(f"{path}: missing token data")
    return dict(
        task=grade.get("task", "sales-accounting"),
        guidance=grade.get("guidance", False),
        rows=grade.get("rows", False),
        constants=grade.get("constants", False),
        reuse=grade.get("reuse", False),
        repetition=path.name.rsplit("-", 1)[-1]
        if grade.get("reuse") and path.name.endswith(("-1", "-2"))
        else None,
        repeated_calls=sum(e.get("repeat", False) for e in events if "mcp_tool" in e)
        if grade.get("reuse")
        else None,
        model=grade["model"],
        protocol=protocol,
        mode=grade["mode"],
        passed=grade["passed"],
        mcp_calls=len(calls),
        pdf_calls=sum(name.startswith("pdf-tools-") for name in calls),
        excel_calls=sum(name.startswith("excel-") for name in calls),
        model_steps=len(steps),
        agent_tool_errors=sum(t["status"] == "error" for t in tools),
        input_uncached=sum(t["input"] for t in steps),
        cache_read=sum(t["cache"]["read"] for t in steps),
        cache_write=sum(t["cache"]["write"] for t in steps),
        output=sum(t["output"] for t in steps),
        reasoning=sum(t["reasoning"] for t in steps),
    )


def trace(db, row):
    """Read only aggregate output sizes from matching OpenCode session parts."""
    vals = db.execute(
        """select id,round((time_idle-time_created)/1000.0,1) from session_v2
    where json_extract(model,'$.providerID') || '/' || json_extract(model,'$.id')=?
    and tokens_cache_read=? and tokens_cache_write=? and tokens_reasoning=? and idle_outcome='succeeded'""",
        [row[k] for k in ("model", "cache_read", "cache_write", "reasoning")],
    ).fetchall()
    if len(vals) != 1:
        raise ValueError("No unique successful session matching model and usage")
    sid, seconds = vals[0]
    row["execute_errors"], row["complexity_steps"] = db.execute(
        """SELECT coalesce(sum(json_extract(data,'$.state.metadata.error')=1),0),
        coalesce(sum(instr(json_extract(data,'$.state.content'),'Tool data too complex')>0
            OR instr(json_extract(data,'$.state.content'),'Local resource limit exceeded')>0),0)
        FROM session_part WHERE session_id=? AND type='tool' AND json_extract(data,'$.name')='execute'""",
        (sid,),
    ).fetchone()
    row["multi_call_steps"] = None
    if row.get("reuse"):
        if not db.execute(
            "SELECT 1 FROM codemode_repl_session WHERE session_id=? AND bytes>0", (sid,)
        ).fetchone():
            raise ValueError("Missing persistent Code Mode snapshot")
        row["multi_call_steps"] = db.execute(
            """
            SELECT count(*) FROM (
              SELECT p.rowid FROM session_part p, json_each(p.data,'$.state.metadata.toolCalls') item
              WHERE p.session_id=? AND p.type='tool' AND json_extract(p.data,'$.name')='execute'
              AND json_extract(item.value,'$.tool') LIKE 'gw.%'
              AND json_extract(item.value,'$.status')='completed'
              GROUP BY p.rowid HAVING count(*) >= 2
            )""",
            (sid,),
        ).fetchone()[0]
    models = db.execute(
        "select distinct json_extract(data,'$.model.providerID')||'/'||json_extract(data,'$.model.id') from session_message where session_id=? and type='assistant'",
        (sid,),
    ).fetchall()
    if models != [(row["model"],)]:
        raise ValueError("Unexpected assistant model")
    usage = db.execute(
        """SELECT sum(json_extract(data,'$.tokens.input')),
    sum(json_extract(data,'$.tokens.output')), sum(json_extract(data,'$.tokens.reasoning')),
    sum(json_extract(data,'$.tokens.cache.read')), sum(json_extract(data,'$.tokens.cache.write'))
    FROM session_message WHERE session_id=? and type='assistant'""",
        (sid,),
    ).fetchone()
    if usage != tuple(
        row[k]
        for k in ("input_uncached", "output", "reasoning", "cache_read", "cache_write")
    ):
        raise ValueError("Assistant usage differs from step totals")
    row["session_seconds"] = seconds
    row["input_including_cache"] = (
        row["input_uncached"] + row["cache_read"] + row["cache_write"]
    )

    sizes = db.execute(
        """
    SELECT sum(length(json_extract(item.value,'$.text')))
    FROM session_part p, json_each(p.data,'$.state.content') item
    WHERE p.session_id=? AND p.type='tool' AND json_extract(p.data,'$.name')='execute'
      AND json_extract(item.value,'$.type')='text'
    GROUP BY p.rowid
    """,
        (sid,),
    ).fetchall()
    row["row_displays"] = db.execute(
        """SELECT count(*) FROM session_part p, json_each(p.data,'$.state.content') item
        WHERE p.session_id=? AND p.type='tool' AND json_extract(p.data,'$.name')='execute'
        AND json_extract(item.value,'$.text') LIKE 'Display only: {columns,rows} represents an array of records in column order.%'""",
        (sid,),
    ).fetchone()[0]
    row["shared_displays"] = db.execute(
        """SELECT count(*) FROM session_part p, json_each(p.data,'$.state.content') item
        WHERE p.session_id=? AND p.type='tool' AND json_extract(p.data,'$.name')='execute'
        AND json_extract(item.value,'$.text') LIKE 'Display only: {columns,rows} represents an array of records in column order. Add shared fields to each record.%'""",
        (sid,),
    ).fetchone()[0]
    row["execute_text_chars"] = sum(n for (n,) in sizes)
    row["largest_execute_chars"] = max((n for (n,) in sizes), default=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--db", type=Path)
    args = parser.parse_args()
    rows = [summarize(path) for path in args.logs]
    if args.db:
        with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
            for row in rows:
                trace(db, row)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
