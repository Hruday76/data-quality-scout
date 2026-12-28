import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import scout


def scan(text):
    return scout.inspect(io.StringIO(text, newline=""))


class ScoutTests(unittest.TestCase):
    def test_types(self):
        values = ["TRUE", "False", "-3", "+.5", "1e5", "NaN", "2026-01-01"]
        self.assertEqual(list(map(scout.infer, values)),
                         ["boolean"] * 2 + ["number"] * 3 + ["text"] * 2)

    def test_missing(self):
        result = scan("a,b\n ,NA\n,0\n")
        self.assertEqual(result["missing_cells"], 2)
        self.assertEqual(result["columns"]["a"]["types"], {})
        self.assertEqual(result["mixed_columns"], ["b"])

    def test_exact_duplicates(self):
        result = scan("a\nx\nx \nx\nx\n")
        self.assertEqual(result["duplicates"], [{"record": i, "first": 1} for i in (3, 4)])

    def test_multiline(self):
        result = scan('a,b\n"one,\ntwo",1\nthree,2\n')
        self.assertEqual(result["rows"], 2)
        self.assertEqual(result["mixed_columns"], [])
        self.assertEqual(result["missing_cells"], 0)
        self.assertEqual(result["duplicates"], [])

    def test_header_only(self):
        self.assertEqual(scan("x\n")["rows"], 0)

    def test_bad_shape(self):
        for data in ["", "a, a", ",b", "a,b\n1", "a\n1,2", "a\n\n"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                scan(data)

    def test_bad_quotes(self):
        with self.assertRaises(csv.Error):
            scan('x\n"open')

    def test_preview(self):
        result = scan("x\n" + "1\n" * 7)
        self.assertIn("1, 2, 3, 4, 5 …", scout.render(result))
        self.assertEqual(result["columns"]["x"]["types"]["number"], list(range(1, 8)))

    def cli(self, path, *flags):
        return subprocess.run([sys.executable, "scout.py", path, *flags],
                              text=True, capture_output=True)

    def test_sample_json(self):
        run = self.cli("samples/orders.csv", "--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["mixed_columns"], ["units"])
        self.assertEqual(result["missing_cells"], 2)
        self.assertEqual(result["duplicates"], [{"record": 4, "first": 1}])
        self.assertNotIn("many", run.stdout)

    def test_sample_text(self):
        run = self.cli("samples/orders.csv")
        self.assertIn("Record 4 repeats record 1", run.stdout)
        self.assertIn('"units" [MIXED]', run.stdout)

    def test_file_handling(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.csv"
            self.assertEqual(self.cli(path).returncode, 2)
            path.write_bytes(b"\xff")
            failed = self.cli(path, "--json")
            self.assertEqual(failed.returncode, 2)
            self.assertEqual(failed.stdout, "")
            self.assertIn("save the file as UTF-8", failed.stderr)
            data = b"\xef\xbb\xbfx\r\n42\r\n"
            path.write_bytes(data)
            self.assertIn("x", json.loads(self.cli(path, "--json").stdout)["columns"])
            self.assertEqual(path.read_bytes(), data)
