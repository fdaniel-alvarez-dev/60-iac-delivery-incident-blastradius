from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent


class SmokeTests(unittest.TestCase):
    def test_validate_baseline_passes(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(REPO_ROOT / "src")
        p = subprocess.run(
            ["python3", "-m", "portfolio_proof", "validate", "--inputs", "examples", "--scope", "baseline"],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(p.returncode, 0, msg=p.stderr)

    def test_demo_report_generated(self) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(REPO_ROOT / "src")
        out_dir = REPO_ROOT / "artifacts"
        out_dir.mkdir(exist_ok=True)
        report_path = out_dir / "report.md"

        p = subprocess.run(
            [
                "python3",
                "-m",
                "portfolio_proof",
                "report",
                "--inputs",
                "examples",
                "--out",
                str(report_path),
            ],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(p.returncode, 0, msg=p.stderr)
        self.assertTrue(report_path.exists())
        md = report_path.read_text(encoding="utf-8")
        self.assertIn("Portfolio Proof Report", md)

        evidence = json.loads((out_dir / "validation.json").read_text(encoding="utf-8"))
        self.assertIn("baseline_findings", evidence)
        self.assertIn("scenario_findings", evidence)

