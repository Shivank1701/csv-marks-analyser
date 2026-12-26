"""Analyse student marks from a CSV file.

Input format (one row per student, one column per subject):

    name,maths,english,science
    Aarav,88,76,92
    Mia,95,91,89

The first column must be called ``name``. Every other column is treated
as a subject, and its values must be numbers (marks out of 100).
Blank or non-numeric marks are treated as missing and skipped when
averages are calculated, rather than crashing the whole run.

Usage:
    python csv_marks_analyser.py sample_marks.csv
    python csv_marks_analyser.py sample_marks.csv --top 3 --chart chart.png
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save charts to a file; no display needed
import matplotlib.pyplot as plt
import pandas as pd


def load_marks(path):
    """Read the CSV and return (DataFrame, list_of_subject_columns).

    Raises ValueError with a plain-English message if the file does not
    look like a marks file.
    """
    df = pd.read_csv(path)

    # Normalise headers so " Name " or "NAME" still work.
    df.columns = [str(c).strip().lower() for c in df.columns]

    if "name" not in df.columns:
        raise ValueError(
            "CSV must have a 'name' column as the first column, "
            f"got columns: {list(df.columns)}"
        )

    subjects = [c for c in df.columns if c != "name"]
    if not subjects:
        raise ValueError("CSV needs at least one subject column besides 'name'.")

    if df.empty:
        raise ValueError("CSV has a header but no student rows.")

    # Force subject columns to numbers. Anything that is not a number
    # (blank, "absent", "-") becomes NaN, which pandas skips in mean().
    for subject in subjects:
        df[subject] = pd.to_numeric(df[subject], errors="coerce")

    if df[subjects].isna().all().all():
        raise ValueError("No numeric marks found in any subject column.")

    return df, subjects


def add_student_average(df, subjects):
    """Return a copy of df with an 'average' column (mean across subjects)."""
    result = df.copy()
    # axis=1 means "across columns", i.e. one average per row/student.
    result["average"] = result[subjects].mean(axis=1)
    return result


def subject_averages(df, subjects):
    """Return a Series of the class average for each subject, highest first."""
    # No axis argument means "down the rows", i.e. one average per column.
    return df[subjects].mean().sort_values(ascending=False)


def top_students(df, n=5):
    """Return the n students with the highest average, best first."""
    ranked = df.dropna(subset=["average"]).sort_values(
        by="average", ascending=False
    )
    return ranked.head(n)[["name", "average"]].reset_index(drop=True)


def save_chart(subject_avg, chart_path):
    """Save a simple bar chart of average mark per subject."""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(subject_avg.index, subject_avg.values)
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.set_xlabel("Subject")
    ax.set_ylabel("Average mark")
    ax.set_title("Class average by subject")
    ax.set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)


def analyse(path, top_n=5, chart_path="subject_averages.png"):
    """Run the full analysis and return a dict of results (used by tests)."""
    df, subjects = load_marks(path)
    df = add_student_average(df, subjects)
    subj_avg = subject_averages(df, subjects)
    top = top_students(df, n=top_n)
    if chart_path:
        save_chart(subj_avg, chart_path)
    return {
        "students": len(df),
        "subjects": subjects,
        "class_average": float(df["average"].mean()),
        "subject_averages": subj_avg,
        "top_students": top,
        "chart_path": chart_path,
    }


def format_report(results):
    lines = [
        f"Students: {results['students']}",
        f"Subjects: {', '.join(results['subjects'])}",
        f"Class average: {results['class_average']:.2f}",
        "",
        "Average by subject (highest first):",
    ]
    for subject, avg in results["subject_averages"].items():
        lines.append(f"  {subject}: {avg:.2f}")
    lines += ["", f"Top {len(results['top_students'])} students:"]
    for rank, row in enumerate(results["top_students"].itertuples(), start=1):
        lines.append(f"  {rank}. {row.name} - {row.average:.2f}")
    if results["chart_path"]:
        lines += ["", f"Chart saved to: {results['chart_path']}"]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analyse student marks from a CSV file."
    )
    parser.add_argument("csv_file", help="Path to the marks CSV file")
    parser.add_argument(
        "--top", type=int, default=5, help="How many top students to show (default 5)"
    )
    parser.add_argument(
        "--chart",
        default="subject_averages.png",
        help="Where to save the bar chart (default subject_averages.png)",
    )
    parser.add_argument(
        "--no-chart", action="store_true", help="Skip saving the chart"
    )
    args = parser.parse_args(argv)

    if not Path(args.csv_file).exists():
        print(f"Error: file not found: {args.csv_file}", file=sys.stderr)
        return 1

    try:
        results = analyse(
            args.csv_file,
            top_n=args.top,
            chart_path=None if args.no_chart else args.chart,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(format_report(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
