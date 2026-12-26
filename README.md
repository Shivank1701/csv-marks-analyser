# csv-marks-analyser

A small Python command-line tool that reads student marks from a CSV file
with pandas, works out each student's average, the class average for each
subject, and the top 5 students, and saves a bar chart of subject averages
with matplotlib.

The one new idea here is pandas: loading tabular data into a DataFrame and 
letting it do the maths row-wise and column-wise.

## Input format

One row per student, one column per subject. The first column must be
called `name`; every other column is treated as a subject.

```csv
name,maths,english,science,history
Aarav,88,76,92,81
Mia,95,91,89,94
```

Blank or non-numeric marks (for example `absent`) are treated as missing
and skipped when averages are calculated, instead of crashing the run.

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python csv_marks_analyser.py sample_marks.csv
python csv_marks_analyser.py sample_marks.csv --top 3 --chart chart.png
python csv_marks_analyser.py sample_marks.csv --no-chart
```

## Example output

Verified run on `sample_marks.csv` (10 students, 4 subjects):

```text
Students: 10
Subjects: maths, english, science, history
Class average: 81.80

Average by subject (highest first):
  maths: 82.20
  english: 81.90
  science: 81.70
  history: 81.40

Top 5 students:
  1. Zara - 93.50
  2. Priya - 93.50
  3. Mia - 92.25
  4. Sofia - 90.75
  5. Ella - 86.25

Chart saved to: subject_averages.png
```

The chart (`subject_averages.png`) is a bar chart of the average mark for
each subject, with the y-axis fixed from 0 to 100 so the bars are not
misleading.

## Tests

```bash
python -m unittest -v
```

8 tests, covering loading, bad input (missing `name` column, no subject
column, non-numeric marks), student averages, subject averages, top-N
ordering, and an end-to-end run that checks the chart file is created.

## How it works, file by file

- `csv_marks_analyser.py` - the whole tool. `load_marks()` reads the CSV
  with `pd.read_csv()`, checks the shape of the data, and forces subject
  columns to numbers with `pd.to_numeric(..., errors="coerce")`.
  `add_student_average()` uses `mean(axis=1)` for one average per student.
  `subject_averages()` uses `mean()` down the rows for one average per
  subject. `top_students()` sorts by average with `sort_values()`.
  `save_chart()` draws the bar chart. `main()` wires up argparse.
- `sample_marks.csv` - 10 made-up students across 4 subjects.
- `test_csv_marks_analyser.py` - unittest tests, no extra test library.
- `requirements.txt` - pandas and matplotlib.
- `subject_averages.png` - chart produced by the verified run above.

## What to learn from this

1. A DataFrame is a table in code: rows, columns, and column names.
2. `axis=1` means across columns (per student), no axis means down rows
   (per subject). This is the single most confusing pandas idea at first.
3. Real data is messy, so clean it on the way in (`errors="coerce"`)
   instead of assuming every cell is a perfect number.

## Try this 

Add a `grade` column in code (not in the CSV): A for average 85+, B for
70+, C for 50+, F below that. Print it next to each top student. Hint:
write a small `grade_for(average)` function first, test it, then use
`df["average"].apply(grade_for)`.
