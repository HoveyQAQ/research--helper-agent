import unittest

from research_agent.models import Paper
from research_agent.ranking import rank_papers


class PaperRankingTests(unittest.TestCase):
    def test_ranks_domain_and_code_relevant_papers_first(self):
        papers = [
            Paper(
                title="A Survey of Generic Image Compression",
                abstract="This paper surveys classical compression methods.",
                url="https://example.test/compression",
                source="fixture",
                year=2024,
                code_url=None,
            ),
            Paper(
                title="Light Field Super Resolution with Mamba State Space Models",
                abstract=(
                    "We study light field image super-resolution, angular-spatial "
                    "feature fusion, PSNR, SSIM, and reproducible PyTorch code."
                ),
                url="https://example.test/lf-mamba",
                source="fixture",
                year=2025,
                code_url="https://github.com/example/lf-mamba",
            ),
            Paper(
                title="Older Light Field Reconstruction",
                abstract="Light field reconstruction with no released implementation.",
                url="https://example.test/old-lf",
                source="fixture",
                year=2020,
                code_url=None,
            ),
        ]

        ranked = rank_papers(
            papers,
            topic="light field super resolution mamba",
            keywords=["light field", "super resolution", "mamba", "psnr", "ssim"],
        )

        self.assertEqual(ranked[0].paper.title, "Light Field Super Resolution with Mamba State Space Models")
        self.assertGreater(ranked[0].score, ranked[1].score)
        self.assertIn("has code", ranked[0].reasons)


if __name__ == "__main__":
    unittest.main()
