import re
from typing import Iterable, List

from .models import Paper, RankedPaper


def _normalize_terms(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _phrase_count(haystack: str, phrase: str) -> int:
    return haystack.count(phrase.lower())


def rank_papers(papers: Iterable[Paper], topic: str, keywords: List[str]) -> List[RankedPaper]:
    topic_terms = set(_normalize_terms(topic))
    ranked = []

    for paper in papers:
        haystack = f"{paper.title} {paper.abstract}".lower()
        haystack_terms = set(_normalize_terms(haystack))
        score = 0.0
        reasons = []

        overlap = topic_terms.intersection(haystack_terms)
        if overlap:
            score += len(overlap) * 1.5
            reasons.append("topic match")

        matched_keywords = [kw for kw in keywords if _phrase_count(haystack, kw) > 0]
        if matched_keywords:
            score += len(matched_keywords) * 2.0
            reasons.append("keyword match")

        if paper.code_url:
            score += 3.0
            reasons.append("has code")

        if paper.year and paper.year >= 2023:
            score += 1.0
            reasons.append("recent")

        ranked.append(RankedPaper(paper=paper, score=score, reasons=reasons))

    return sorted(ranked, key=lambda item: item.score, reverse=True)

