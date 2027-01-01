"""python -m eda data.csv --out report/"""

import argparse
from pathlib import Path

import pandas as pd

from eda import analyses
from eda.llm import ModelError, choose_steps
from eda.plan import default_plan, problem_with
from eda.report import write_report


def load(path):
    try:
        return pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="cp1252", encoding_errors="replace")


def explore(path, out, use_model=True, choose=choose_steps):
    data = load(path)
    if data.empty:
        raise SystemExit(f"{path} has no rows.")
    notes, steps = [], None
    if use_model:
        try:
            steps = choose(data)
            notes.append("A language model chose the analyses. The numbers were calculated from the data.")
        except ModelError as error:
            notes.append(f"The standard analyses were used, because {error}.")
    if steps is None:
        steps = default_plan(data)

    sections = [
        (part(data), "") for part in (analyses.overview, analyses.number_summary, analyses.missing_values)
    ]
    for step in steps:
        if problem := problem_with(step, data):
            notes.append(f"Skipped {step.analysis}: {problem}.")
        else:
            sections.append((analyses.run(step, data), step.reason))
    return write_report(Path(out), Path(path).name, sections, notes), notes


def main(arguments=None):
    parser = argparse.ArgumentParser(
        prog="python -m eda", description="Explore a CSV file and write a report."
    )
    parser.add_argument("data", type=Path, help="the CSV file")
    parser.add_argument("--out", type=Path, required=True, help="folder for the report")
    parser.add_argument("--no-llm", action="store_true", help="run the standard analyses without a model")
    options = parser.parse_args(arguments)
    if not options.data.is_file():
        parser.error(f"{options.data} does not exist.")
    try:
        path, notes = explore(options.data, options.out, use_model=not options.no_llm)
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        parser.error(f"{options.data} could not be read: {error}")
    print(*notes, f"Saved {path}", sep="\n")


if __name__ == "__main__":
    main()
