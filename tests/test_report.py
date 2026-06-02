import tempfile
import unittest
from pathlib import Path

from research_agent.models import Paper, RankedPaper
from research_agent.report import write_scout_report


class ReportTests(unittest.TestCase):
    def test_writes_markdown_report_with_approval_status(self):
        paper = Paper(
            title="Light Field Super Resolution with Mamba",
            abstract="A reproducible light field super-resolution method.",
            url="https://example.test/paper",
            source="fixture",
            year=2025,
            code_url="https://github.com/example/repo",
        )
        ranked = [RankedPaper(paper=paper, score=12.5, reasons=["topic match", "has code"])]

        with tempfile.TemporaryDirectory() as tmp:
            output = write_scout_report(
                ranked_papers=ranked,
                topic="light field super resolution",
                output_dir=Path(tmp),
                approved_for_training=False,
            )

            text = output.read_text(encoding="utf-8")

        self.assertIn("# Research Scout Report", text)
        self.assertIn("Training execution: NOT APPROVED", text)
        self.assertIn("Light Field Super Resolution with Mamba", text)
        self.assertIn("https://github.com/example/repo", text)

    def test_writes_llm_note_when_available(self):
        paper = Paper(
            title="Light Field Super Resolution with Mamba",
            abstract="A reproducible light field super-resolution method.",
            url="https://example.test/paper",
            source="fixture",
            year=2025,
            code_url=None,
        )

        with tempfile.TemporaryDirectory() as tmp:
            output = write_scout_report(
                ranked_papers=[RankedPaper(paper=paper, score=1.0, reasons=[])],
                topic="light field super resolution",
                output_dir=Path(tmp),
                approved_for_training=False,
                llm_note="Read the top papers and verify code links.",
            )
            text = output.read_text(encoding="utf-8")

        self.assertIn("## LLM Research Plan", text)
        self.assertIn("Read the top papers and verify code links.", text)


if __name__ == "__main__":
    unittest.main()
