"""Select up to two previously unused single-API tasks per service, before seeing any grades."""

import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

source = Path("replay/I-PTC/ptc_bench/data/main.jsonl")
families = defaultdict(list)
for line in source.read_text().splitlines():
    item = json.loads(line)
    if len(item["involved_classes"]) == 1:
        families[item["involved_classes"][0]].append(item["id"])

assert len(families) == 9 and sum(map(len, families.values())) == 77
rng = random.Random(3676)
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["suite", "commit", "split", "id", "APIs", "role"])
for service, ids in sorted(families.items()):
    for key in rng.sample(sorted(ids), min(len(ids), 2)):
        out.writerow(
            [
                "PTC-Bench",
                "fa4462e5ad1ea3cde2011aaf6396de5d76da4489",
                "main",
                key,
                service,
                "transfer",
            ]
        )
