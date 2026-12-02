import json
from collections import Counter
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
    return "| " + " | ".join(cells) + " |"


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
