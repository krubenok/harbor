"""Publish only value type and byte counts, never the captured payloads."""

import csv
import json
from pathlib import Path

from trial import models

root = Path("expanded")
with (root / "verified.csv").open(newline="") as source:
    rows = list(csv.DictReader(source))

metrics = []
for row in rows:
    task, model, arm = (row[k] for k in ("task", "model", "arm"))
    name = f"{task}-{models.index(model)}-{arm}"
    sizes = json.loads((root / "runs" / f"{name}.sizes").read_text())
    assert len(sizes) == int(row["calls"]) - int(row["errors"])
    for i, (kind, value, legacy, typed, single) in enumerate(sizes):
        assert kind in {"object", "array", "string", "boolean", "number", "null"}
        assert 0 < value < min(legacy, typed, single)
        metrics.append([task, model, arm, i, kind, value, legacy, typed, single])

with (root / "sizes.csv").open("w", newline="") as dest:
    writer = csv.writer(dest, lineterminator="\n")
    writer.writerow(
        [
            "task",
            "model",
            "source_arm",
            "index",
            "kind",
            "value_bytes",
            "released_bytes",
            "typed_bytes",
            "released_short_text_bytes",
        ]
    )
    writer.writerows(metrics)
print(len(metrics), "matched successful results")
