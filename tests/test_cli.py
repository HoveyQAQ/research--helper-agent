import tempfile
import unittest
from pathlib import Path

from research_agent.cli import main


class CliTests(unittest.TestCase):
    def test_scout_writes_report_from_fixture_papers(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main(
                [
                    "scout",
                    "--topic",
                    "light field super resolution mamba",
                    "--keywords",
                    "light field,mamba,psnr,ssim",
                    "--output-dir",
                    tmp,
                ]
            )
            reports = list(Path(tmp).glob("scout-report-*.md"))

        self.assertEqual(code, 0)
        self.assertEqual(len(reports), 1)

    def test_run_command_blocks_training_without_approval(self):
        code = main(["run-command", "python train.py --epochs 100"])

        self.assertEqual(code, 2)

    def test_run_command_allows_training_with_explicit_approval(self):
        code = main(["run-command", "python train.py --epochs 1", "--approve-run"])

        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
