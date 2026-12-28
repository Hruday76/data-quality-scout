# Data Quality Scout

Check a CSV before loading it into a pipeline. Runs locally with Python 3.9+ and its standard library. Tested on Python 3.13.9. No setup beyond an existing Python interpreter.

## Try the synthetic orders

From the project directory run

    python3 scout.py samples/orders.csv
    python3 scout.py samples/orders.csv --json
    python3 check.py

To save the full report, redirect stdout to a new filename. Never redirect to your input file because the shell truncates it before Python starts.

    python3 scout.py samples/orders.csv --json > orders-report.json
    python3 -m json.tool orders-report.json

Expected summary

    Data Quality Scout | 5 records | 3 columns
    Missing cells: 2 | Duplicate rows: 1 | Mixed columns: 1

Record 2 lacks units and record 5 lacks a payment flag. Check the source for record 3's text quantity before converting units to numbers. Confirm whether record 4 really repeats the purchase in record 1 before removing anything.

## Reading the results

- Count data records from 1, skipping the header. A quoted multiline field belongs to one record. Text previews show up to five locations per group. JSON lists every location.
- Empty or whitespace-only cells are missing. NA and null count as text. The missing_cells total includes repeated rows.
- Duplicate matching compares every parsed field exactly, including spaces and case. Each later occurrence points to the first in duplicates. Its length is the duplicate count.
- Inference trims whitespace and recognizes true/false ignoring case, signed or unsigned decimal numbers including scientific notation, and otherwise text. Dates are text and numeric IDs count as numbers. A column with multiple nonblank types appears in mixed_columns. All-blank columns have no inferred type.
- In JSON, rows is the record count. Each entry in columns has a missing list and types mapping inferred types to record numbers. For example, columns.units.types.text is [3]. Headers appear in reports, data values do not.

## Input and limitations

Use comma-separated UTF-8 (optional BOM), standard double quotes and unique, nonempty headers after trimming. Header-only files are valid. Blank physical records and uneven rows fail. The standard csv reader uses strict mode and its default field size limit. Exit 0 means the scan completed, even with findings. Exit 2 signals usage, file, encoding or parsing errors on stderr.

Use files that fit comfortably in memory. Exact duplicate tracking stores unique rows and the report stores cell locations. Inference can flag legitimate mixtures and cannot validate business rules. Scout never repairs records.

## Local release

Run the commands above from the supplied checkout. To unpack the tagged source into a fresh folder with Git and tar, run

    mkdir ../scout-demo && git archive v1.0.0 | tar -x -C ../scout-demo
    cd ../scout-demo
    python3 check.py
    python3 scout.py samples/orders.csv --json
