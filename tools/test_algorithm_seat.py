#!/usr/bin/env python3
import io
import json
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import algorithm_seat as A  # noqa: E402


class AlgorithmSeat(unittest.TestCase):
    def test_qa_tester_prints_steps(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = A.main(["qa-tester", "--json"])
        self.assertEqual(code, 0)
        obj = json.loads(buf.getvalue())
        self.assertTrue(obj["steps"])

    def test_director_is_not_a_seat(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = A.main(["creative-director"])
        self.assertEqual(code, 3)


if __name__ == "__main__":
    unittest.main()
