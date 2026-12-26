"""Run randomized full Code Mode sessions per task and model."""

import argparse
import csv
import itertools
import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

STUDIES = {
    "pilot": (3676, ("search", "stubs")),
    "cue": (7362, ("guide", "both")),
    "confirm": (11028, ("search", "guide")),
    "transfer": (14704, ("search", "guide")),
    "display": (18380, ("guide", "rows")),
    "paging": (22056, ("search", "pages")),
    "fresh": (25732, ("search", "pages")),
}
MODELS = (6, 7)
ARMS = ("legacy", "typed")


def plan(label):
    seed, views = STUDIES[label]
    directories = {v: Path(f"op-{label}-{v}") for v in views}
    selections = {
        (d / "expanded/selection.csv").read_text() for d in directories.values()
    }
    assert len(selections) == 1
    tasks = [
        x["id"]
        for x in csv.DictReader(selections.pop().splitlines())
        if x["split"] == "main"
    ]
    assert tasks and len(tasks) == len(set(tasks))
    rng = random.Random(seed)
    treatments = list(
        itertools.product(views, ("typed",) if label == "display" else ARMS)
    )
    # Rotate each shuffle to balance the order across blocks.
    for n, (task, model) in enumerate(itertools.product(tasks, MODELS)):
        offset = n % len(treatments)
        if not offset:
            rng.shuffle(treatments)
        for i, (view, arm) in enumerate(treatments[offset:] + treatments[:offset]):
            yield n, task, model, i, view, arm, directories[view]


def run(block):
    for _, task, model, _, view, arm, directory in block:
        print("start", task, model, view, arm, flush=True)
        result = subprocess.run(
            [sys.executable, "-Bu", "expanded/trial.py", task, str(model), arm],
            env={
                **os.environ,
                "SEP3676_VIEW": "stubs" if view in ("stubs", "both") else "search",
                "SEP3676_CUE": str(int(view in ("guide", "both", "rows", "pages"))),
                "SEP3676_ROWS": str(int(view == "rows")),
            },
            cwd=directory,
            check=False,
        )
        if result.returncode:
            print("FAILED", task, model, view, arm, flush=True)
            return False
    return True


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("label", choices=STUDIES)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    assert os.environ.get("SEP3676_BASELINE", "2026-07-28") == "2026-07-28"
    jobs = list(plan(args.label))
    if args.dry_run:
        for job in jobs:
            print(*job)
    else:
        with ThreadPoolExecutor(args.workers) as pool:
            results = list(
                pool.map(
                    run,
                    [
                        list(g)
                        for _, g in itertools.groupby(jobs, key=lambda job: job[0])
                    ],
                )
            )
        if not all(results):
            sys.exit(1)
