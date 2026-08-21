import tempfile
import unittest
from pathlib import Path

from csvslice.engine import (
    QueryError,
    parse_columns,
    parse_predicate,
    parse_where,
    read_rows,
    render_csv,
    run_query,
)
from csvslice.model import Query


SAMPLE = "id,name,status\n1,Ada,active\n2,Grace,idle\n3,Alan,active\n"


class ParseTests(unittest.TestCase):
    def test_predicate_splits_once(self):
        predicate = parse_predicate("note=a=b")
        self.assertEqual(predicate.column, "note")
        self.assertEqual(predicate.value, "a=b")

    def test_predicate_requires_separator(self):
        with self.assertRaises(QueryError):
            parse_predicate("status")

    def test_columns_drop_blank_parts(self):
        projection = parse_columns(" id , , name ")
        self.assertEqual(projection.columns, ("id", "name"))

    def test_where_keeps_order(self):
        predicates = parse_where(["status=active", "name=Ada"])
        self.assertEqual([item.column for item in predicates], ["status", "name"])


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "sample.csv"
        self.path.write_text(SAMPLE, encoding="utf-8")

    def test_filter_and_project(self):
        header, rows = read_rows(self.path)
        query = Query(
            projection=parse_columns("id,name"),
            predicates=parse_where(["status=active"]),
        )
        columns, projected = run_query(header, rows, query)
        self.assertEqual(columns, ["id", "name"])
        self.assertEqual(
            projected,
            [{"id": "1", "name": "Ada"}, {"id": "3", "name": "Alan"}],
        )

    def test_all_columns_when_unset(self):
        header, rows = read_rows(self.path)
        columns, projected = run_query(header, rows, Query())
        self.assertEqual(columns, ["id", "name", "status"])
        self.assertEqual(len(projected), 3)

    def test_unknown_column_is_rejected(self):
        header, rows = read_rows(self.path)
        with self.assertRaises(QueryError):
            run_query(header, rows, Query(projection=parse_columns("missing")))

    def test_render_preserves_header(self):
        header, rows = read_rows(self.path)
        columns, projected = run_query(
            header, rows, Query(predicates=parse_where(["status=active"]))
        )
        lines = render_csv(columns, projected).strip().splitlines()
        self.assertEqual(lines[0], "id,name,status")
        self.assertEqual(len(lines), 3)

    def test_empty_match_set_keeps_header(self):
        header, rows = read_rows(self.path)
        columns, projected = run_query(
            header, rows, Query(predicates=parse_where(["status=archived"]))
        )
        self.assertEqual(projected, [])
        self.assertEqual(render_csv(columns, projected).strip(), "id,name,status")
