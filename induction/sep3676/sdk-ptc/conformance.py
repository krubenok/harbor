"""Rebuild the public SDK evidence with the conformance CLI and no inference."""

import csv
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def check(sdk, runner, subject, scenario, args):
    with tempfile.TemporaryDirectory() as results:
        subprocess.run(
            [
                "node",
                runner,
                subject,
                *args,
                "--spec-version",
                "draft",
                "--scenario",
                scenario,
                "-o",
                results,
            ],
            cwd=sdk,
            check=True,
            timeout=120,
            stdout=sys.stderr,
        )
        (path,) = Path(results).glob("*/checks.json")
        reports = json.loads(path.read_text())
    assert len({r["id"] for r in reports}) == len(reports) == 19
    (wire,) = [r for r in reports if r["id"] == "wire-schema-valid"]
    assert (
        wire["details"]["messagesValidated"] > 0 and not wire["details"]["violations"]
    )
    print(
        subject, wire["details"]["messagesValidated"], "wire messages", file=sys.stderr
    )
    for row in reports:
        assert row["status"] == "SUCCESS", (subject, row["id"], row["status"])
    return [(subject, r["id"], r["status"]) for r in reports]


def run(sdk, runner):
    fixtures = Path("test/integration/test/__fixtures__")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        address = sock.getsockname()
    port = str(address[1])
    with subprocess.Popen(
        ["node", "--import", "tsx", fixtures / "typedServer.ts"],
        cwd=sdk,
        env={**os.environ, "PORT": port},
        stdout=sys.stderr,
    ) as server:
        try:
            deadline = time.monotonic() + 30
            while True:
                if server.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError("SDK server did not start")
                try:
                    with socket.create_connection(address, timeout=1):
                        break
                except ConnectionRefusedError:
                    time.sleep(0.1)
            rows = check(
                sdk,
                runner,
                "server",
                "typed-results",
                ["--url", f"http://127.0.0.1:{port}/mcp"],
            )
        finally:
            server.terminate()
    rows += check(
        sdk,
        runner,
        "client",
        "typed-results-client",
        ["--command", f"node --import tsx {fixtures}/typedClient.ts"],
    )
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["subject", "check", "status"])
    writer.writerows(rows)


if __name__ == "__main__":
    run(
        Path(sys.argv[1]).resolve(strict=True),
        Path(sys.argv[2], "dist/index.js").resolve(strict=True),
    )
