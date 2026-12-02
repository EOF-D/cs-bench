"""Run hidden tests in an offline OrbStack container."""

import subprocess
import tempfile
import uuid
from pathlib import Path

from . import config
from .records import TestRun

TAIL_LINES = 20

# unittest prints these lines around each failure.
BLOCK_RULE = "=" * 70
SECTION_RULE = "-" * 70


def parse_failures(output: str) -> dict[str, str]:
    """Map each failed test, as "test_x (mod.Class.test_x)", to its traceback."""
    failures: dict[str, str] = {}

    for block in output.split(BLOCK_RULE):
        header, _, body = block.strip().partition(SECTION_RULE)
        if not header.startswith(("FAIL: ", "ERROR: ")):
            continue

        # Keep the whole traceback, so the report can cite the failing line.
        name = header.split(": ", 1)[1].strip()
        failures[name] = body.split(SECTION_RULE)[0].strip()

    return failures


def run_tests(
    files: dict[str, str],
    test_file: str,
    tests: str,
    data_files: dict[str, str],
    timeout: int = config.TEST_TIMEOUT_S,
) -> TestRun:
    """Run the hidden tests against `files` in an offline container."""
    with tempfile.TemporaryDirectory() as tmp:
        # Fixtures first, so code and tests win a name clash.
        written = {**data_files, **files, test_file: tests}
        for name, code in written.items():
            (Path(tmp) / name).write_text(code, encoding="utf-8")

        container = f"bench-{uuid.uuid4().hex}"
        name_args = ["--name", container]
        mount_args = ["-v", f"{tmp}:/work", "-w", "/work"]
        test_args = ["python", "-m", "unittest", Path(test_file).stem]

        cmd = [
            *config.DOCKER,
            "run",
            *config.SANDBOX_FLAGS,
            *name_args,
            *mount_args,
            config.IMAGE,
            *test_args,
        ]

        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            remove = [*config.DOCKER, "rm", "-f", container]
            subprocess.run(remove, capture_output=True)
            return TestRun(passed=False, failed={}, timed_out=True, tail="")

    output = proc.stdout + proc.stderr

    return TestRun(
        passed=proc.returncode == 0,
        failed=parse_failures(output),
        timed_out=False,
        tail="\n".join(output.splitlines()[-TAIL_LINES:]),
    )
