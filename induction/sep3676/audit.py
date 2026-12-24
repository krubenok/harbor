"""Check fixture and server prerequisites without starting any models."""

import argparse
import csv
import json
import sys
import tomllib
from pathlib import Path


def audit(suite, checkout):
    tasks = Path(__file__).resolve().parents[1] / "tasks/toolathlon"
    for key in json.loads(suite.read_text())["tasks"]:
        name = key.replace("_", "-")
        folder = tasks / name
        spec = tomllib.loads((folder / "task.toml").read_text())
        servers = set(spec["metadata"]["needed_mcp_servers"])
        missing = servers - {"memory", "excel", "filesystem"}
        pdf_task = name in {
            "course-schedule",
            "reimbursement-form-filler",
            "university-course-selection",
        }
        if pdf_task:
            missing.discard("pdf-tools")
        source = checkout / "tasks" / spec["environment"]["env"]["TOOLATHLON_TASK"]
        ready = (folder / "instruction.md").is_file() and all(
            (source / part).is_dir()
            for part in ("initial_workspace", "groundtruth_workspace", "evaluation")
        )
        status = "unqualified"
        if ready and name == "sales-accounting" and not missing:
            status = "pilot"
        if ready and pdf_task and missing in ({"terminal"}, {"fetch"}):
            status = "restricted"
        if (
            ready
            and name in {"excel-market-research", "excel-data-transformation"}
            and missing == {"terminal"}
        ):
            status = "restricted"
        yield dict(
            task=name,
            status=status,
            servers=" ".join(sorted(servers)),
            missing_servers=" ".join(sorted(missing)),
            local_fixture_dirs=ready,
            preprocess=(source / "preprocess/main.py").exists(),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("suite", type=Path)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    rows = list(audit(args.suite, args.checkout))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
