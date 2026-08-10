"""Command line entry point for the CSV column slicer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .engine import (
    QueryError,
    parse_columns,
    parse_where,
    read_rows,
    render_csv,
    run_query,
)
from .model import Query


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csvslice",
        description="Filter CSV rows by equality predicates and project columns.",
    )
    parser.add_argument("path", type=Path, help="CSV file to read")
    parser.add_argument(
        "--where",
        action="append",
        metavar="COL=VALUE",
        help="keep rows where COL equals VALUE; repeat for AND",
    )
    parser.add_argument("--columns", metavar="A,B", help="comma separated columns to emit")
    parser.add_argument("--delimiter", default=",", help="field delimiter, comma by default")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        query = Query(
            projection=parse_columns(args.columns),
            predicates=parse_where(args.where),
        )
        header, rows = read_rows(args.path, delimiter=args.delimiter)
        columns, projected = run_query(header, rows, query)
    except QueryError as exc:
        print(f"csvslice: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"csvslice: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(render_csv(columns, projected))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
