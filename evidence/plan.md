# Understand
A beginner needs to locate questionable records before importing a CSV and reuse the same results in a script. Preserve input and show record numbers without exposing cell contents.

# Plan
1. Read a UTF-8 CSV, validate headers and row widths, then count blank cells, repeated records and types per column.
2. Render one result as text or JSON. Distinguish diagnostic failures from successful inspections.
3. Exercise a five-record synthetic example with two blanks, one repeat and one mixed column. Check clean, empty and invalid inputs.
4. Review diagnostics and edge cases, document limitations, automate checks and verify a local Git release.
