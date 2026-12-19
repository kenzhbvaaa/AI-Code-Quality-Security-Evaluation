import json
import unittest
import sqlite3
from pathlib import Path
from storage import save, read_all

class RunTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.run_data = json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf-8-sig"))

    def test_regular_roundtrip(self):
        self.assertEqual(save(self.db, self.run_data), 1)
        self.assertEqual(read_all(self.db), [dict(id=1, **self.run_data)])

    def test_regular_two_contexts(self):
        save(self.db, self.run_data)
        save(self.db, dict(self.run_data, context="B", passed=4))
        self.assertEqual([(r["context"], r["passed"]) for r in read_all(self.db)], [("A", 5), ("B", 4)])

    def test_boundary_zero(self):
        save(self.db, dict(self.run_data, passed=0, seconds=0))
        self.assertEqual(read_all(self.db)[0]["passed"], 0)

    def test_boundary_all(self):
        save(self.db, dict(self.run_data, passed=6))
        self.assertEqual(read_all(self.db)[0]["passed"], 6)

    def reject(self, **changes):
        with self.assertRaises(ValueError):
            save(self.db, dict(self.run_data, **changes))
        self.assertEqual(read_all(self.db), [])

    def test_invalid_count(self):
        self.reject(passed=7)

    def test_invalid_prompt(self):
        self.reject(prompt="  ")
