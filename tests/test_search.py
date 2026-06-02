import json
import unittest

from research_agent.search import (
    attach_code_links,
    code_repositories_as_papers,
    filter_relevant_repositories,
    parse_arxiv_feed,
    parse_github_repositories,
    parse_openalex_works,
    parse_semantic_scholar_search,
)
from research_agent.models import CodeRepository, Paper


class SearchParserTests(unittest.TestCase):
    def test_parse_arxiv_feed_extracts_papers(self):
        feed = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <id>http://arxiv.org/abs/2501.12345v1</id>
            <title>Light Field Super-Resolution with Mamba</title>
            <summary>We model angular-spatial light field dependencies.</summary>
            <published>2025-01-02T00:00:00Z</published>
          </entry>
        </feed>
        """

        papers = parse_arxiv_feed(feed)

        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0].title, "Light Field Super-Resolution with Mamba")
        self.assertEqual(papers[0].year, 2025)
        self.assertEqual(papers[0].source, "arxiv")
        self.assertEqual(papers[0].url, "http://arxiv.org/abs/2501.12345v1")

    def test_parse_arxiv_feed_extracts_github_url_from_summary(self):
        feed = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <id>http://arxiv.org/abs/2501.12345v1</id>
            <title>Detail-Preserving Transformer for Light Field Super-Resolution</title>
            <summary>Our code is available at https://github.com/example/official-lfsr.</summary>
            <published>2025-01-02T00:00:00Z</published>
          </entry>
        </feed>
        """

        papers = parse_arxiv_feed(feed)

        self.assertEqual(papers[0].code_url, "https://github.com/example/official-lfsr")

    def test_parse_openalex_works_extracts_best_open_url(self):
        payload = {
            "results": [
                {
                    "display_name": "Mamba for Light Field Reconstruction",
                    "publication_year": 2024,
                    "abstract_inverted_index": {
                        "Light": [0],
                        "field": [1],
                        "reconstruction": [2],
                    },
                    "primary_location": {"landing_page_url": "https://doi.org/10.0000/test"},
                    "id": "https://openalex.org/W123",
                }
            ]
        }

        papers = parse_openalex_works(json.dumps(payload))

        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0].title, "Mamba for Light Field Reconstruction")
        self.assertEqual(papers[0].abstract, "Light field reconstruction")
        self.assertEqual(papers[0].source, "openalex")
        self.assertEqual(papers[0].url, "https://doi.org/10.0000/test")

    def test_parse_github_repositories_extracts_code_results(self):
        payload = {
            "items": [
                {
                    "full_name": "example/lf-mamba",
                    "html_url": "https://github.com/example/lf-mamba",
                    "description": "Light field super-resolution with Mamba",
                    "stargazers_count": 42,
                    "updated_at": "2026-01-01T00:00:00Z",
                }
            ]
        }

        repos = parse_github_repositories(json.dumps(payload))

        self.assertEqual(len(repos), 1)
        self.assertEqual(repos[0].name, "example/lf-mamba")
        self.assertEqual(repos[0].url, "https://github.com/example/lf-mamba")
        self.assertEqual(repos[0].stars, 42)

    def test_parse_semantic_scholar_extracts_papers(self):
        payload = {
            "data": [
                {
                    "title": "Light Field Super-Resolution with State Space Models",
                    "abstract": "A paper about angular-spatial reconstruction.",
                    "url": "https://www.semanticscholar.org/paper/test",
                    "year": 2025,
                    "externalIds": {"ArXiv": "2501.12345"},
                }
            ]
        }

        papers = parse_semantic_scholar_search(json.dumps(payload))

        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0].source, "semantic_scholar")
        self.assertEqual(papers[0].url, "https://www.semanticscholar.org/paper/test")
        self.assertEqual(papers[0].year, 2025)

    def test_code_repositories_can_be_reported_as_candidates(self):
        repos = parse_github_repositories(
            json.dumps(
                {
                    "items": [
                        {
                            "full_name": "example/lf-mamba",
                            "html_url": "https://github.com/example/lf-mamba",
                            "description": "Light field super-resolution with Mamba",
                            "stargazers_count": 42,
                            "updated_at": "2026-01-01T00:00:00Z",
                        }
                    ]
                }
            )
        )

        papers = code_repositories_as_papers(repos)

        self.assertEqual(papers[0].source, "github")
        self.assertEqual(papers[0].code_url, "https://github.com/example/lf-mamba")
        self.assertIn("42 stars", papers[0].abstract)

    def test_filter_relevant_repositories_drops_generic_ai_lists(self):
        repos = [
            CodeRepository(
                name="example/awesome-ai",
                url="https://github.com/example/awesome-ai",
                description="A curated list of AI papers and tools",
                stars=100,
            ),
            CodeRepository(
                name="example/light-field-super-resolution",
                url="https://github.com/example/light-field-super-resolution",
                description="Light field super resolution benchmark code",
                stars=20,
            ),
        ]

        filtered = filter_relevant_repositories("light field super resolution", repos)

        self.assertEqual([repo.name for repo in filtered], ["example/light-field-super-resolution"])

    def test_attach_code_links_ignores_irrelevant_repository(self):
        paper = Paper(
            title="Light Field Super-Resolution with Mamba",
            abstract="A method for spatial angular light field restoration.",
            url="https://arxiv.org/abs/2501.00000",
            source="arxiv",
            year=2025,
        )
        repos = [
            CodeRepository(
                name="example/random-stars",
                url="https://github.com/example/random-stars",
                description="A generic list of AI papers and tools",
                stars=10,
            )
        ]

        linked = attach_code_links([paper], repos)

        self.assertIsNone(linked[0].code_url)

    def test_attach_code_links_accepts_relevant_repository(self):
        paper = Paper(
            title="Light Field Super-Resolution with Mamba",
            abstract="A method for spatial angular light field restoration.",
            url="https://arxiv.org/abs/2501.00000",
            source="arxiv",
            year=2025,
        )
        repos = [
            CodeRepository(
                name="example/light-field-mamba-sr",
                url="https://github.com/example/light-field-mamba-sr",
                description="Official code for light field super resolution with Mamba",
                stars=10,
            )
        ]

        linked = attach_code_links([paper], repos)

        self.assertEqual(linked[0].code_url, "https://github.com/example/light-field-mamba-sr")


if __name__ == "__main__":
    unittest.main()
