import json
from collections import Counter
from pathlib import Path
from statistics import mean

import attrs

from . import config
from .grading import grade
from .prepare import load_problems
from .records import Problem, Response, Row
from .submission import parse_submission

HUMAN = "human"
MISSING = "-"

# Problem ids go between these in the summary table.
SUMMARY_HEAD = ["model", "passed"]
SUMMARY_TAIL = ["PEP 8 issues", "average time", "total cost", "cost per pass"]

SUMMARY_LEGEND = [
    "- **passed**: total samples passed for each model.",
    "- **p1, p2, ...**: the same but per problem.",
    "- **PEP 8 issues**: average pycodestyle warnings per graded sample.",
    "- **cost per pass**: total cost divided by passing samples.",
]

FAILURE_COLUMNS = ["problem", "sample", "result", "reason", "out tokens", "time"]

RESULT_LEGEND = [
    "- **wrong**: tests ran and some failed.",
    "- **crash**: the code died before any test ran.",
    f"- **timeout**: tests ran longer than {config.TEST_TIMEOUT_S}s.",
    "- **no answer**: the response was missing required files.",
]

# Stop reasons which mean the model has finished.
CLEAN_STOPS = {None, "end_turn", "stop"}

# Longest error line shown in the report.
MAX_ERROR_CHARS = 120


def grade_all(problems: dict[str, Problem]) -> list[Row]:
    rows = [
        grade(HUMAN, 0, problem, problem.reference) for problem in problems.values()
    ]

    for path in sorted(config.RESPONSES_DIR.glob("*/*/*.json")):
        model, problem_id = path.parent.parent.name, path.parent.name
        if model not in config.MODELS or problem_id not in problems:
            print(f"warning: skipping {path} (unknown model or problem)")
            continue

        problem = problems[problem_id]
        response = Response(**json.loads(path.read_text(encoding="utf-8")))
        files = parse_submission(response.text, problem.files)
        rows.append(grade(model, int(path.stem), problem, files, response))

    return rows


def format_time(seconds: float | None) -> str:
    if seconds is None:
        return MISSING

    if seconds < 120:
        return f"{seconds:.0f}s"

    return f"{seconds / 60:.1f}min"


def format_passed(rows: list[Row]) -> str:
    if not rows:
        return MISSING

    return f"{sum(row.status == 'pass' for row in rows)}/{len(rows)}"


def markdown_row(cells: list[str]) -> str:
    return "| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |"


def markdown_table(header: list[str], body: list[list[str]]) -> str:
    rows = [markdown_row(header), markdown_row(["---"] * len(header))]
    return "\n".join(rows + [markdown_row(cells) for cells in body])


def summarize(model: str, rows: list[Row], problems: dict[str, Problem]) -> list[str]:
    solved = sum(row.status == "pass" for row in rows)
    pep8 = [row.pep8 for row in rows if row.pep8 is not None]

    # NOTE: Rows without a time (human with unknown minutes) are left out.
    timed = [row.latency_s for row in rows if row.latency_s is not None]
    total_cost = sum(row.cost_usd for row in rows)
    priced = model != HUMAN

    return [
        model,
        f"{format_passed(rows)} ({solved / len(rows):.0%})",
        *[
            format_passed([row for row in rows if row.problem == problem_id])
            for problem_id in problems
        ],
        f"{mean(pep8):.1f}" if pep8 else MISSING,
        format_time(mean(timed) if timed else None),
        f"${total_cost:.2f}" if priced else MISSING,
        f"${total_cost / solved:.2f}" if priced and solved else MISSING,
    ]


def test_name(entry: str) -> str:
    """Turn "test_x (mod.Class.test_x)" into "test_x"."""
    return entry.split(" (", 1)[0]


def is_exception(line: str) -> bool:
    """True for lines like "NameError: name 'x' is not defined"."""
    name = line.split(":", 1)[0]
    return name.isidentifier() and name.endswith(("Error", "Exception"))


def last_error(output: str) -> str:
    errors = [
        line.strip() for line in output.splitlines() if is_exception(line.strip())
    ]

    return errors[-1][:MAX_ERROR_CHARS] if errors else "no error output"


def exception_text(traceback: str) -> str:
    """The exception at the end of a traceback, which may span several lines."""
    lines = traceback.splitlines()
    start = next((i for i, line in enumerate(lines) if is_exception(line)), len(lines))

    return "\n".join(lines[start:])


def error_summary(exception: str) -> str:
    if not exception.startswith("AssertionError"):
        return last_error(exception)

    text = exception.removeprefix("AssertionError: ")
    body, _, note = text.rpartition(" : ")
    if body:
        return note

    first = text.splitlines()[0]
    return "value did not match expected" if " != " in first else first


def test_link(problem: str, traceback: str) -> str:
    """Markdown link to the last line of the test file in a traceback."""
    lines = [line.strip() for line in traceback.splitlines()]
    frames = [line for line in lines if line.startswith('File "')]

    for frame in reversed(frames):
        name = Path(frame.split('"')[1]).name
        if not name.endswith("_test.py"):
            continue

        number = frame.split(", line ")[1].split(",")[0]
        path = (config.PROBLEMS_DIR / problem / name).relative_to(config.ROOT)
        return f"[{name}:{number}]({path.as_posix()}#L{number})"

    return ""


def cite(text: str, problem: str, traceback: str) -> str:
    link = test_link(problem, traceback)
    return f"{text} {link}" if link else text


def result_label(row: Row) -> str:
    if row.status == "no_code":
        return "no answer"

    if row.status == "test_fail":
        return "wrong" if row.failed_tests else "crash"

    return row.status


def failure_reason(row: Row) -> str:
    if row.status == "timeout":
        return f"tests ran longer than {config.TEST_TIMEOUT_S}s"

    if row.status == "no_code" and row.stop_reason == "length":
        return f"hit the {config.MAX_TOKENS:,} token limit before answering"

    if row.status == "no_code":
        return "response was missing required files"

    if not row.failed_tests:
        return cite(last_error(row.tail), row.problem, row.tail)

    # The same test often fails in several classes; describe it once.
    tracebacks: dict[str, str] = {}
    for entry, traceback in row.failed_tests.items():
        tracebacks.setdefault(test_name(entry), traceback)

    lines: list[str] = []
    for name, traceback in sorted(tracebacks.items()):
        summary = error_summary(exception_text(traceback))
        lines.append(f"{name}: {cite(summary, row.problem, traceback)}")

    return "<br>".join(lines)


def reason(row: Row) -> str:
    notes = [failure_reason(row)]

    if row.banned:
        notes.append("banned import: " + ", ".join(row.banned))

    if row.stop_reason not in CLEAN_STOPS and row.status != "no_code":
        notes.append(f"stop_reason={row.stop_reason}")

    return "; ".join(notes)


def failure_row(row: Row) -> list[str]:
    return [
        row.problem,
        str(row.sample),
        result_label(row),
        reason(row),
        MISSING if row.output_tokens is None else f"{row.output_tokens:,}",
        format_time(row.latency_s),
    ]


def failure_section(
    model: str, rows: list[Row], problems: dict[str, Problem]
) -> list[str]:
    order = list(problems)
    failed = sorted(
        (row for row in rows if row.status != "pass"),
        key=lambda row: (order.index(row.problem), row.sample),
    )

    if not failed:
        return [f"### {model}", "", "No failures.", ""]

    body = [failure_row(row) for row in failed]
    return [f"### {model}", "", markdown_table(FAILURE_COLUMNS, body), ""]


def missing_sample_warnings(
    model: str, rows: list[Row], problems: dict[str, Problem]
) -> list[str]:
    expected = config.NUM_SAMPLES
    counts = Counter(row.problem for row in rows)

    return [
        f"- `{model}/{problem_id}` has {counts[problem_id]} of {expected} samples"
        for problem_id in problems
        if counts[problem_id] < expected
    ]


def build_report(rows: list[Row], problems: dict[str, Problem]) -> str:
    by_model = {
        model: [row for row in rows if row.model == model]
        for model in [*config.MODELS, HUMAN]
    }

    models = [model for model, model_rows in by_model.items() if model_rows]

    warnings: list[str] = []
    for model in models:
        if model != HUMAN:
            warnings += missing_sample_warnings(model, by_model[model], problems)

    parts = [
        "# csbench report",
        "## Summary",
        markdown_table(
            [*SUMMARY_HEAD, *problems, *SUMMARY_TAIL],
            [summarize(model, by_model[model], problems) for model in models],
        ),
        "",
        *SUMMARY_LEGEND,
        "",
    ]

    if warnings:
        parts += ["## Incomplete coverage", ""]
        parts += warnings
        parts += [
            "",
            "Pass rates above count only the samples that exist, so these models "
            "are not directly comparable to the complete ones.",
            "",
        ]

    parts += ["## Failures", "", *RESULT_LEGEND, ""]
    for model in models:
        parts += failure_section(model, by_model[model], problems)

    return "\n".join(parts).rstrip()


def score() -> None:
    problems = load_problems()
    if not problems:
        raise SystemExit("problem set is empty; run prepare first")

    rows = grade_all(problems)
    config.RESULTS_FILE.write_text(
        json.dumps([attrs.asdict(row) for row in rows], indent=2),
        encoding="utf-8",
    )

    report = build_report(rows, problems)
    config.REPORT_FILE.write_text(report + "\n", encoding="utf-8")

    print(report)
