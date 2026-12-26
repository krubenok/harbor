"""Select up to two previously unused single-API tasks per service, before seeing any grades."""

import argparse
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument(
    "--fresh", action="store_true", help="Exclude the original transfer panel"
)
fresh = parser.parse_args().fresh

source = Path("replay/I-PTC/ptc_bench/data/main.jsonl")
families = defaultdict(list)
for line in source.read_text().splitlines():
    item = json.loads(line)
    if len(item["involved_classes"]) == 1:
        families[item["involved_classes"][0]].append(item["id"])

assert len(families) == 9 and sum(map(len, families.values())) == 77
used = set()
if fresh:
    with Path(__file__).with_name("transfer-tasks.csv").open(newline="") as f:
        used = {row["id"] for row in csv.DictReader(f)}
        assert len(used) == 16
rng = random.Random(22056 if fresh else 3676)
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["suite", "commit", "split", "id", "APIs", "role"])
for service, ids in sorted(families.items()):
    available = sorted(set(ids) - used)
    for key in rng.sample(available, min(len(available), 2)):
        out.writerow(
            [
                "PTC-Bench",
                "fa4462e5ad1ea3cde2011aaf6396de5d76da4489",
                "main",
                key,
                service,
                "fresh" if fresh else "transfer",
            ]
        )
