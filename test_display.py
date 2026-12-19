"""Regression tests for the example in the project walkthrough."""

import tempfile
import unittest
from pathlib import Path

from check_display import Snapshot, compare, replay


class FanCheckTests(unittest.TestCase):
    def test_walkthrough(self):
        rows = [(t, s.age_seconds, compare(s)) for t, s in replay()]
        self.assertEqual(rows, [
            (0, 0, "states agree"),
            (3, 3, "check disagreement"),
            (6, 6, "stale report"),
            (9, 0, "observation missing"),
            (12, 3, "states agree"),
        ])

    def test_limit_includes_exact_age(self):
        self.assertEqual(compare(Snapshot("fan", 5, False, False)), "states agree")
        self.assertEqual(compare(Snapshot("fan", 6, False, False)), "stale report")

    def test_two_second_limit(self):
        stale = [t for t, s in replay() if compare(s, 2) == "stale report"]
        self.assertEqual(stale, [3, 6, 12])

    def test_missing_is_not_off(self):
        _, sample = list(replay())[3]
        self.assertIs(sample.reported_on, False)
        self.assertIsNone(sample.observed_on)

    def test_new_report_resets_age_even_if_state_unchanged(self):
        readings = self.read("1,on,on\n10,on,off\n")
        self.assertEqual(readings[-1][1].age_seconds, 0)

    def test_invalid_trace(self):
        cases = ["", "0,,off", "2,on,on\n1,off,off", "0,on,on\n0,on,on",
                 "1,on", "0,maybe,on", "0,on,unknown", "-1,on,on", "x,on,on"]
        for rows in cases:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.read(rows)

    def test_invalid_age(self):
        with self.assertRaises(ValueError):
            compare(Snapshot("fan", 0, True, True), -1)

    def read(self, rows):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.csv"
            path.write_text("second,board_update,observed_motion\n" + rows, encoding="utf-8")
            return list(replay(path))


if __name__ == "__main__":
    unittest.main()
