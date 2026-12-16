import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from csvslice.cli import main


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "sample.csv"
        self.path.write_text("id,name,status\n1,Ada,active\n", encoding="utf-8")

    def run_cli(self, argv):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = main(argv)
        return code, stderr.getvalue()

    def test_bad_predicate_exits_two(self):
        code, message = self.run_cli([str(self.path), "--where", "status"])
        self.assertEqual(code, 2)
        self.assertIn("column=value", message)

    def test_missing_file_exits_one(self):
        missing = Path(self.tmp.name) / "absent.csv"
        code, message = self.run_cli([str(missing)])
        self.assertEqual(code, 1)
        self.assertIn("absent.csv", message)

    def test_projection_output(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main([str(self.path), "--where", "status=active", "--columns", "id"])
        self.assertEqual(code, 0)
        self.assertEqual(stdout.getvalue().strip().splitlines(), ["id", "1"])
