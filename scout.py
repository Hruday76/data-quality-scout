"""Inspect a CSV without altering it."""
import argparse
import csv
import json
import re
import sys


def infer(value):
    if value.casefold() in {"true", "false"}:
        return "boolean"
    if re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value):
        return "number"
    return "text"


def inspect(stream):
    reader = csv.reader(stream, strict=True)
    names = [name.strip() for name in next(reader, [])]
    if not names or not all(names) or len(set(names)) != len(names):
        raise ValueError("Provide a header with unique, nonempty column names.")
    columns = {name: {"missing": [], "types": {}} for name in names}
    seen = {}
    repeats = []
    rows = 0
    for rows, row in enumerate(reader, 1):
        if len(row) != len(names):
            raise ValueError(f"Record {rows} has {len(row)} fields, expected {len(names)}.")
        key = tuple(row)
        first = seen.setdefault(key, rows)
        if first != rows:
            repeats.append({"record": rows, "first": first})
        for name, cell in zip(names, row):
            value = cell.strip()
            column = columns[name]
            if value:
                column["types"].setdefault(infer(value), []).append(rows)
            else:
                column["missing"].append(rows)
    return {
        "rows": rows,
        "columns": columns,
        "missing_cells": sum(len(c["missing"]) for c in columns.values()),
        "duplicates": repeats,
        "mixed_columns": [n for n, c in columns.items() if len(c["types"]) > 1],
    }


def render(result):
    def locations(numbers):
        shown = ", ".join(map(str, numbers[:5]))
        return shown + (" …" if len(numbers) > 5 else "")

    columns = result["columns"]
    repeats = result["duplicates"]
    lines = [
        f"Data Quality Scout | {result['rows']} records | {len(columns)} columns",
        f"Missing cells: {result['missing_cells']} | Duplicate rows: {len(repeats)}"
        f" | Mixed columns: {len(result['mixed_columns'])}",
        "", "Records start at 1 after the header. Showing up to 5 per group.",
    ]
    for name, column in columns.items():
        label = " [MIXED]" if len(column["types"]) > 1 else ""
        lines.append(f"\n{json.dumps(name)}{label}")
        for kind, ids in [("missing", column["missing"]), *column["types"].items()]:
            if ids:
                lines.append(f"  {kind} ({len(ids)}) at records {locations(ids)}")
        if not column["types"]:
            lines.append("  No type inferred")
    if repeats:
        lines.append("\nDuplicate rows")
        for item in repeats[:5]:
            lines.append(f"  Record {item['record']} repeats record {item['first']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="UTF-8 CSV with a header")
    parser.add_argument("--json", action="store_true", help="emit all record numbers as JSON")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            result = inspect(stream)
    except UnicodeDecodeError:
        print("Cannot inspect CSV: save the file as UTF-8.", file=sys.stderr)
        return 2
    except (OSError, ValueError, csv.Error) as error:
        print(f"Cannot inspect CSV: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2) if args.json else render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
