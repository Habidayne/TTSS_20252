"""Kiem tra dau vao cua build/integrate (sau make)."""
import csv
import os
import subprocess
import unittest
from pathlib import Path

EXE = Path(__file__).resolve().parents[1] / "build" / ("integrate.exe" if os.name == "nt" else "integrate")


class IntegrateCliTests(unittest.TestCase):
    def run_integrate(self, *args):
        return subprocess.run([str(EXE), *args], capture_output=True, text=True, timeout=30)

    def test_invalid_parameters(self):
        cases = [("--n", "0"), ("--n", "-2"), ("--n", "1.5"),
                 ("--n", "1e100"), ("--n", "abc"), ("--tol", "0"),
                 ("--tol", "-1"), ("--tol", "nan"), ("--tol", "inf"),
                 ("--k", "0"), ("--k", "99999999999999"), ("--threads", "0"),
                 ("--threads", "2abc"), ("--maxdepth", "-1"), ("--cutoff", "-1"),
                 ("--chunk", "-1"), ("--warmup", "-1"), ("--reps", "0"), ("--tol",)]
        for args in cases:
            with self.subTest(args=args):
                result = self.run_integrate(*args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")

    def test_scientific_n_and_odd_n(self):
        result = self.run_integrate("--n", "3e0", "--reps", "1", "--warmup", "0", "--header")
        self.assertEqual(result.returncode, 0, result.stderr)
        row, = csv.DictReader(result.stdout.splitlines())
        self.assertEqual(int(row["evals"]), 5)


if __name__ == "__main__":
    unittest.main()
