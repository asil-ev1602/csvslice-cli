"""Row filtering and column projection over delimited text files."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Iterable, Iterator

from .model import Predicate, Projection, Query


class QueryError(ValueError):
    """Raised when a where or columns expression cannot be parsed."""


def parse_predicate(text: str) -> Predicate:
    column, sep, value = text.partition("=")
    if not sep or not column.strip():
        raise QueryError(f"expected column=value, got {text!r}")
    return Predicate(column=column.strip(), value=value.strip())


def parse_where(items: Iterable[str] | None) -> tuple[Predicate, ...]:
    return tuple(parse_predicate(item) for item in items or ())


def parse_columns(text: str | None) -> Projection:
    if not text:
        return Projection()
    names = tuple(part.strip() for part in text.split(",") if part.strip())
    if not names:
        raise QueryError("column list is empty")
    return Projection(columns=names)


def read_rows(path: Path, delimiter: str = ",") -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        header = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    if not header:
        raise QueryError(f"{path} has no header row")
    return header, rows


def select_rows(rows: Iterable[dict[str, str]], query: Query) -> Iterator[dict[str, str]]:
    for row in rows:
        if query.accepts(row):
            yield query.projection.select(row)


def run_query(
    header: list[str], rows: Iterable[dict[str, str]], query: Query
) -> tuple[list[str], list[dict[str, str]]]:
    unknown = [name for name in query.projection.columns if name not in header]
    if unknown:
        raise QueryError(f"unknown column(s): {', '.join(unknown)}")
    columns = query.projection.header(header)
    return columns, list(select_rows(rows, query))


def render_csv(columns: list[str], rows: Iterable[dict[str, str]]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({name: row.get(name, "") for name in columns})
    return buffer.getvalue()
