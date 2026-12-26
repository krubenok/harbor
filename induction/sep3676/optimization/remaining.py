"""Assign every remaining main task by ID and API family before running any more trials."""

import csv
import json
import sys
from pathlib import Path

from run import selection

previous = [
    row["id"]
    for label in ("pilot", "confirm", "transfer", "fresh")
    for row in csv.DictReader(selection(label).splitlines())
    if row["split"] == "main"
]
assert len(previous) == len(set(previous)) == 50
source = Path("replay/I-PTC/ptc_bench/data/main.jsonl")
families = {}
for line in source.read_text().splitlines():
    item = json.loads(line)
    assert item["id"] not in families
    families[item["id"]] = item["involved_classes"]
assert len(families) == 100 and set(previous) < families.keys()

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["suite", "commit", "split", "id", "APIs", "role"])
for task, services in families.items():
    if task in previous:
        continue
    [service] = services
    out.writerow(
        [
            "PTC-Bench",
            "fa4462e5ad1ea3cde2011aaf6396de5d76da4489",
            "main",
            task,
            service,
            "complete",
        ]
    )
