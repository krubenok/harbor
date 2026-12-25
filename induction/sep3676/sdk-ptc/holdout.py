"""Write the complement of the pre-existing five tasks, preserving dataset order."""

import csv
import json
import sys
from pathlib import Path

source = Path("I-PTC/ptc_bench/data/main.jsonl")
with Path(sys.argv[1]).open(newline="") as file:
    selection = list(csv.DictReader(file))
seen = {r["id"] for r in selection}
assert len(seen) == len(selection) == 5
(revision,) = {r["commit"] for r in selection}
tasks = [
    task
    for line in source.read_text().splitlines()
    if len((task := json.loads(line))["involved_classes"]) > 1
]
assert len(tasks) == 23 and seen <= {t["id"] for t in tasks}
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["suite", "commit", "split", "id", "APIs", "role"])
for task in tasks:
    if task["id"] not in seen:
        writer.writerow(
            [
                "PTC-Bench",
                revision,
                "main",
                task["id"],
                "+".join(task["involved_classes"]),
                "held-out",
            ]
        )
