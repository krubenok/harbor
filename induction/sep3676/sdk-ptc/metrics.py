"""Verify model, stop reason, token counters and REPL use against the private session DB.

Adapted from ../ptc/report.py. A valid model response can stop after discovery
without executing code. Such attempts stay in the denominator with reuse=False.
"""

import csv
import json
import sqlite3
from pathlib import Path


def trace(db, r, sid, tokens):
    model, status, sec = db.execute(
        """select json_extract(model,'$.providerID')||'/'||json_extract(model,'$.id'),idle_outcome,round((time_idle-time_created)/1000.0,1) from session_v2 where id=?""",
        (sid,),
    ).fetchone()
    assert model == r["model"]
    timed_out = r.get("cutoff") == "wall_timeout"
    if timed_out:
        assert status is None and sec is None
        sec = 900.0
    else:
        assert status == "succeeded"
    a = db.execute(
        """select json_extract(data,'$.model.providerID')||'/'||json_extract(data,'$.model.id'),json_extract(data,'$.tokens') from session_message where type='assistant' and session_id=?""",
        (sid,),
    ).fetchall()
    assert {m for m, v in a} == {model}
    if timed_out:
        a = [(m, v) for m, v in a if v is not None]
    assert sorted(json.dumps(json.loads(v), sort_keys=True) for m, v in a) == sorted(
        json.dumps(t, sort_keys=True) for t in tokens
    ), sid
    r["session_seconds"] = sec
    r["input_including_cache"] = (
        r["input_uncached"] + r["cache_write"] + r["cache_read"]
    )
    cells = db.execute(
        """select data from session_part where session_id=? and type='tool'""", (sid,)
    ).fetchall()
    assert len(cells) == r["cells"]
    meta = []
    sizes = []
    displays = []
    r["complexity_steps"] = 0
    for (data,) in cells:
        cell = json.loads(data)
        assert cell["name"] == "execute"
        st = cell["state"]
        meta.append(st.get("metadata", {}))
        text = "".join(c["text"] for c in st.get("content", []) if c["type"] == "text")
        sizes.append(len(text))
        displays.append(text)
        r["complexity_steps"] += int(
            "Tool data too complex" in text or "Local resource limit exceeded" in text
        )
    r["execute_errors"] = sum(bool(m.get("error")) for m in meta)
    r["multi_call_steps"] = sum(
        sum(
            t["tool"].startswith("gw.") and t["status"] == "completed"
            for t in m.get("toolCalls", [])
        )
        >= 2
        for m in meta
    )
    r["row_displays"] = sum(
        text.startswith("Display only: {columns,rows}") for text in displays
    )
    r["shared_displays"] = sum(
        "Add shared fields to each record" in text for text in displays
    )
    r["execute_text_chars"] = sum(sizes)
    r["largest_execute_chars"] = max(sizes, default=0)


db = sqlite3.connect(
    "file:../home/.local/share/opencode/opencode-local.db?mode=ro", uri=True
)
rows = []
for file in sorted(Path("expanded/runs").glob("*.json")):
    r = json.loads(file.read_text())
    sid = r.pop("session")
    r.pop("detail")
    if r.get("cutoff") in {"wall_timeout", "post_stop_timeout"}:
        assert not file.with_suffix(".log").exists()
        assert not r["passed"] or r["cutoff"] == "post_stop_timeout"
        tokens = [
            json.loads(t)
            for (t,) in db.execute(
                """select json_extract(data,'$.tokens') from session_message
                   where session_id=? and type='assistant'""",
                (sid,),
            )
            if t is not None
        ]
        assert len(tokens) == r["steps"]
        assert sum(t["output"] for t in tokens) == r["output"]
    else:
        events = [
            json.loads(line)
            for line in file.with_suffix(".log").read_bytes().splitlines()
            if line.startswith(b"{")
        ]
        steps = [e["part"] for e in events if e["type"] == "step_finish"]
        assert steps[-1]["reason"] == "stop" and len(steps) == r["steps"]
        assert not any(e["type"] == "error" for e in events)
        emitted = [e["part"]["tool"] for e in events if e["type"] == "tool_use"]
        assert emitted == ["execute"] * r["cells"]
        tokens = [step["tokens"] for step in steps]
        assert sum(t["output"] for t in tokens) == r["output"]
        assert {e["sessionID"] for e in events if "sessionID" in e} == {sid}
    r.update(
        reuse=bool(r["cells"]),
        cache_read=sum(x["cache"]["read"] for x in tokens),
        cache_write=sum(x["cache"]["write"] for x in tokens),
        input_uncached=sum(x["input"] for x in tokens),
        reasoning=sum(x["reasoning"] for x in tokens),
    )
    trace(db, r, sid, tokens)
    assert (
        r["input"] == r["input_including_cache"]
        and r["input"] - r["cache_read"] == r["excl_reads"]
    )
    assert (
        not r["cells"]
        or db.execute(
            "select count(*) from codemode_repl_session where session_id=? and bytes>0",
            (sid,),
        ).fetchone()[0]
    )
    rows.append(r)
if any("cutoff" in r for r in rows):
    for r in rows:
        r.setdefault("cutoff", "")
with Path("expanded/replay.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(len(rows), "verified")
