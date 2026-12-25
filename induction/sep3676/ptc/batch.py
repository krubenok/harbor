import concurrent.futures
import csv
import os
import random
import subprocess
import sys

os.umask(0o077)
if sys.argv[1] not in ("new", "previous", "all"):
    raise ValueError("Use new, previous or all")
tasks = [
    x["id"]
    for x in csv.DictReader(open("expanded/selection.csv"))
    if x["split"] == "main"
]
rng = random.Random(3676)
pairs = [
    (t, str(m), rng.sample(["typed", "legacy"], 2)) for t in tasks for m in range(8)
]


def run(job):
    t, m, arms = job
    for arm in arms:
        r = subprocess.run([sys.executable, "-Bu", "expanded/trial.py", t, m, arm])
        if r.returncode:
            print("FAILED", t, m, arm, flush=True)
            return False
    return True


with concurrent.futures.ThreadPoolExecutor(4) as pool:
    results = list(
        pool.map(
            run,
            [
                p
                for p in pairs
                if sys.argv[1] == "all" or (int(p[1]) < 4) == (sys.argv[1] == "new")
            ],
        )
    )
    if not all(results):
        sys.exit(1)
