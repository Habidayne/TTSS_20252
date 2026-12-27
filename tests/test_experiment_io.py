"""Test runner/CSV bang du lieu gia lap, khong can GPU."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from experiment_io import HEADERS, campaign, validate_output, verify_campaign
import run_experiments as runner

ARGS = ["--mode", "omp_reduction", "--n", 1000, "--threads", 2]
HEADER = ",".join(HEADERS["dot"]) + "\n"
ROW = "main,omp_reduction,int,1000,2,0,0.001,0.002,0.003,10,10,0\n"


class ValidationTests(unittest.TestCase):
    def test_valid_and_exact_repetitions(self):
        self.assertEqual(len(validate_output(HEADER + ROW, "dot", "main", ARGS, 1)), 1)

    def test_wrong_rows_rejected(self):
        for payload, reps in [(HEADER, 1), (HEADER + ROW, 2),
                              (HEADER + ROW + ROW, 2),
                              (HEADER + ROW.replace(",2,0,", ",4,0,"), 1),
                              (HEADER + ROW.replace("0.002", "nan"), 1),
                              (HEADER + ROW.replace("0.002", "0"), 1),
                              (HEADER + ROW.rstrip("\n") + ",extra\n", 1),
                              ("wrong\n" + ROW, 1)]:
            with self.subTest(payload=payload, reps=reps), self.assertRaises(ValueError):
                validate_output(payload, "dot", "main", ARGS, reps)

    def test_cuda_csv_schema(self):
        args = ["--mode", "cuda_reduce", "--n", 1000, "--block", 256]
        csv = ",".join(HEADERS["dot_cuda"]) + "\n"
        csv += "cuda,cuda_reduce,int,1000,256,0,0.001,0.01,0.002,0.013,10,10,0\n"
        self.assertEqual(len(validate_output(csv, "dot_cuda", "cuda", args, 1)), 1)

    def test_adaptive_csv_schema(self):
        args = ["--method", "adapt_task", "--func", "f3", "--tol", 1e-9,
                "--threads", 4, "--cutoff", 12]
        csv = ",".join(HEADERS["integrate"]) + "\n"
        csv += "main,adapt_task,f3,0,1.000e-09,1,4,-,0,12,0,0,0.002,0.002,1,0,0,5,nan\n"
        self.assertEqual(len(validate_output(csv, "integrate", "main", args, 1)), 1)


class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.results = self.root / "results"
        (self.root / "build").mkdir()
        (self.root / "build" / ("dot" + runner.EXE)).touch()

    def run_fake(self, stdout, code=0, stderr=""):
        process = Mock(returncode=code)
        process.communicate.return_value = (stdout, stderr)
        info = {"timestamp": "test"}
        with patch.object(runner, "ROOT", self.root), \
                patch.object(runner, "_win_pin"), \
                patch.object(runner.subprocess, "Popen", return_value=process) as popen:
            with campaign(self.results, "trial", info) as (stage, manifest):
                path = stage / "raw_dot_trial.csv"
                manifest[path.name] = runner.run_set("dot", "dot", [("main", ARGS)],
                                                     path, 1, 0, os.environ.copy())
            self.assertIn("--header", popen.call_args.args[0])

    def test_success_and_manifest(self):
        self.run_fake(HEADER + ROW)
        verify_campaign(self.results, "trial")
        path = self.results / "raw_dot_trial.csv"
        original = path.read_bytes()
        path.write_bytes(original.replace(b"\n", b"\r\n"))
        verify_campaign(self.results, "trial")  # Git checkout on Windows
        path.write_bytes(original + b"extra\n")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            verify_campaign(self.results, "trial")
        path.unlink()
        with self.assertRaisesRegex(ValueError, "thieu"):
            verify_campaign(self.results, "trial")

    def test_nonzero_exit_no_published_data(self):
        with self.assertRaisesRegex(ValueError, "exit=2"):
            self.run_fake(HEADER + ROW, code=2, stderr="test failure")
        self.assertFalse((self.results / "raw_dot_trial.csv").exists())
        self.assertFalse((self.results / "env_trial.json").exists())
        self.assertIn("test failure", (self.results / "run_failed_trial.log").read_text())

    def test_zero_exit_incomplete_no_published_data(self):
        with self.assertRaisesRegex(ValueError, "can 1 dong"):
            self.run_fake(HEADER)
        self.assertFalse((self.results / "raw_dot_trial.csv").exists())
        self.assertTrue((self.results / "run_failed_trial.log").exists())

    def test_existing_tag_protected(self):
        self.run_fake(HEADER + ROW)
        original = (self.results / "raw_dot_trial.csv").read_bytes()
        with self.assertRaisesRegex(ValueError, "tag da ton tai"):
            self.run_fake(HEADER)
        self.assertEqual((self.results / "raw_dot_trial.csv").read_bytes(), original)

    def test_legacy_readable(self):
        self.results.mkdir()
        verify_campaign(self.results, "legacy")


if __name__ == "__main__":
    unittest.main()
