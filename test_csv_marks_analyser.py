"""Tests for csv_marks_analyser. Run: python -m unittest -v"""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from csv_marks_analyser import (
    add_student_average,
    analyse,
    load_marks,
    subject_averages,
    top_students,
)

SAMPLE = """name,maths,english
Aarav,80,60
Mia,100,90
Liam,50,50
"""


def write_csv(text):
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".csv", delete=False, encoding="utf-8"
    )
    tmp.write(text)
    tmp.close()
    return tmp.name


class TestLoadMarks(unittest.TestCase):
    def test_loads_subjects(self):
        df, subjects = load_marks(write_csv(SAMPLE))
        self.assertEqual(subjects, ["maths", "english"])
        self.assertEqual(len(df), 3)

    def test_missing_name_column_raises(self):
        with self.assertRaises(ValueError):
            load_marks(write_csv("student,maths\nAarav,80\n"))

    def test_no_subject_column_raises(self):
        with self.assertRaises(ValueError):
            load_marks(write_csv("name\nAarav\n"))

    def test_non_numeric_mark_becomes_missing_not_crash(self):
        df, subjects = load_marks(write_csv("name,maths,english\nAarav,absent,60\n"))
        self.assertTrue(pd.isna(df.loc[0, "maths"]))
        self.assertEqual(df.loc[0, "english"], 60)


class TestAverages(unittest.TestCase):
    def setUp(self):
        df, subjects = load_marks(write_csv(SAMPLE))
        self.df = add_student_average(df, subjects)
        self.subjects = subjects

    def test_student_average_across_subjects(self):
        aarav = self.df[self.df["name"] == "Aarav"].iloc[0]
        self.assertAlmostEqual(aarav["average"], 70.0)

    def test_subject_averages_highest_first(self):
        avg = subject_averages(self.df, self.subjects)
        self.assertEqual(list(avg.index), ["maths", "english"])
        self.assertAlmostEqual(avg["maths"], (80 + 100 + 50) / 3)

    def test_top_students_order_and_limit(self):
        top = top_students(self.df, n=2)
        self.assertEqual(list(top["name"]), ["Mia", "Aarav"])


class TestAnalyseEndToEnd(unittest.TestCase):
    def test_analyse_and_chart_file_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            chart = Path(tmp) / "chart.png"
            results = analyse(write_csv(SAMPLE), top_n=2, chart_path=str(chart))
            self.assertEqual(results["students"], 3)
            self.assertTrue(chart.exists())
            self.assertGreater(chart.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
