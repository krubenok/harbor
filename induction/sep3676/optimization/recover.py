"""Account for an interrupted run at the runner's existing 900-second wall limit.
Run from a private group directory only after trial.py exits with TimeoutError.
"""

import asyncio
import csv
import json
import os
import sqlite3
import sys

sys.path.insert(0, "expanded")
from gateway import BASELINE  # noqa: E402
from ptcadapter import PTC  # noqa: E402
from trial import models, runs  # noqa: E402


def identify(db, start, model, prompt):
    rows = db.execute(
        """
        select s.id, s.time_created, s.time_idle, s.idle_outcome, m.data
        from session_v2 s join session_message m on s.id=m.session_id
        where s.time_created between ? and ? and m.type='user'
        and json_extract(s.model,'$.providerID')||'/'||json_extract(s.model,'$.id')=?
        """,
        (start * 1000, (start + 60) * 1000, model),
    )
    matches = [
        (sid, t, end, status)
        for sid, t, end, status, user in rows
        if json.loads(user)["text"].startswith(prompt)
    ]
    assert len(matches) == 1, len(matches)
    ((sid, t, end, status),) = matches
    assert (end is None and status is None) or (end and status == "succeeded")
    return sid, t, end


async def recover(task, m, arm):
    with (runs.parent / "selection.csv").open(newline="") as f:
        assert task in {row["id"] for row in csv.DictReader(f)}
    assert m in (6, 7) and arm in ("legacy", "typed") and BASELINE == "2026-07-28"
    base = runs / f"{task}-{m}-{arm}"
    assert not any(
        base.with_suffix(ext).exists() for ext in [".json", ".calls", ".log"]
    )
    err = base.with_suffix(".stderr")
    assert err.stat().st_size == 0
    start = err.stat().st_mtime
    db = sqlite3.connect(
        "file:../home/.local/share/opencode/opencode-local.db?mode=ro", uri=True
    )
    b = PTC(task)
    await b.setup()
    sid, created, end = identify(db, start, models[m], b.prompt)
    assistants = [
        json.loads(x[0])
        for x in db.execute(
            "select data from session_message where session_id=? and type='assistant' order by seq",
            (sid,),
        )
    ]
    cells = [
        json.loads(x[0])
        for x in db.execute(
            "select data from session_part where session_id=? and type='tool'", (sid,)
        )
    ]
    assert all(c["name"] == "execute" for c in cells)
    final = assistants[-1].get("finish")
    assert all(a.get("finish") in {"tool-calls", "stop"} for a in assistants[:-1])
    assert (final == "stop" and end) or (end is None and final in {"tool-calls", None})
    text = ""
    if end:
        answer = db.execute(
            """select json_extract(p.data,'$.text') from session_part p
            join session_message m on p.message_id=m.id
            where p.session_id=? and p.type='text' order by m.seq desc, p.time_created desc limit 1""",
            (sid,),
        ).fetchone()
        if answer:
            text = answer[0]
        assert end <= (start + 900) * 1000
    tokens = [a["tokens"] for a in assistants if a.get("tokens")]
    assert tokens and len(tokens) in [len(assistants), len(assistants) - 1]
    print(task, m, arm, len(cells), "cells,", len(tokens), "recorded model steps")
    assert created >= start * 1000
    if "--check" in sys.argv:
        return
    wire = base.with_suffix(".wire")
    assert 899 <= wire.stat().st_mtime - start <= 990
    calls = [
        [c["name"], c["error"], c["bytes"]]
        for c in json.loads(wire.read_text())
        if c["method"] == "tools/call"
    ]
    assert calls and not any(c[1] for c in calls)
    values = base.with_suffix(".private").read_text().splitlines()[1:]
    assert len(values) == len(calls)
    for row in values:
        name, args, value = json.loads(row)
        # Recovery can reconstruct a read-only simulator. Refuse state changes.
        assert name.split("-", 1)[1].startswith(("get_", "list_"))
        result, _ = await b.call(name, args)
        assert result == value
    grade = b.grade(text)
    assert end or not grade["passed"]
    reads = sum(t["cache"]["read"] for t in tokens)
    fresh = sum(t["input"] + t["cache"]["write"] for t in tokens)
    row = dict(
        task=task,
        protocol="draft-sep-3676" if arm == "typed" else BASELINE,
        model=models[m],
        arm=arm,
        **grade,
        calls=len(calls),
        errors=0,
        cells=len(cells),
        steps=len(tokens),
        input=fresh + reads,
        excl_reads=fresh,
        output=sum(t["output"] for t in tokens),
        session=sid,
    )
    row["cutoff"] = "post_stop_timeout" if end else "wall_timeout"
    with base.with_suffix(".calls").open("x") as f:
        json.dump(calls, f)
    with base.with_suffix(".json").open("x") as f:
        json.dump(row, f)


if __name__ == "__main__":
    os.umask(0o077)
    if not __debug__ or sys.argv[4:] not in ([], ["--check"]):
        raise SystemExit(
            "Use Python assertions and pass task, model index, arm and optional --check"
        )
    asyncio.run(recover(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
