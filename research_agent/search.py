import json
import re
import urllib.parse
import xml.etree.ElementTree as ET
from typing import List, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .models import CodeRepository, Paper


USER_AGENT = "research-helper-agent/0.1"
GITHUB_URL_RE = re.compile(r"https?://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


def _clean_text(value: Optional[str]) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def _extract_github_url(text: str) -> Optional[str]:
    match = GITHUB_URL_RE.search(text)
    if not match:
        return None
    return match.group(0).rstrip(".,);]")


def _fetch_text(url: str, timeout_seconds: int = 30) -> str:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout_seconds) as response:
        return response.read().decode("utf-8")


def parse_arxiv_feed(text: str) -> List[Paper]:
    namespace = {"atom": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(text)
    papers: List[Paper] = []

    for entry in root.findall("atom:entry", namespace):
        title = _clean_text(entry.findtext("atom:title", default="", namespaces=namespace))
        abstract = _clean_text(entry.findtext("atom:summary", default="", namespaces=namespace))
        url = _clean_text(entry.findtext("atom:id", default="", namespaces=namespace))
        published = _clean_text(entry.findtext("atom:published", default="", namespaces=namespace))
        year = int(published[:4]) if published[:4].isdigit() else None
        if title and url:
            papers.append(
                Paper(
                    title=title,
                    abstract=abstract,
                    url=url,
                    source="arxiv",
                    year=year,
                    code_url=_extract_github_url(abstract),
                )
            )

    return papers


def _abstract_from_inverted_index(index: Optional[dict]) -> str:
    if not index:
        return ""
    positions = []
    for word, offsets in index.items():
        for offset in offsets:
            positions.append((offset, word))
    return " ".join(word for _, word in sorted(positions))


def parse_openalex_works(text: str) -> List[Paper]:
    data = json.loads(text)
    papers: List[Paper] = []

    for item in data.get("results", []):
        title = _clean_text(item.get("display_name"))
        location = item.get("primary_location") or {}
        url = location.get("landing_page_url") or item.get("doi") or item.get("id") or ""
        abstract = _clean_text(_abstract_from_inverted_index(item.get("abstract_inverted_index")))
        year = item.get("publication_year")
        if title and url:
            papers.append(
                Paper(
                    title=title,
                    abstract=abstract,
                    url=url,
                    source="openalex",
                    year=year if isinstance(year, int) else None,
                )
            )

    return papers


def parse_github_repositories(text: str) -> List[CodeRepository]:
    data = json.loads(text)
    repos: List[CodeRepository] = []

    for item in data.get("items", []):
        name = _clean_text(item.get("full_name"))
        url = _clean_text(item.get("html_url"))
        if name and url:
            repos.append(
                CodeRepository(
                    name=name,
                    url=url,
                    description=_clean_text(item.get("description")),
                    stars=int(item.get("stargazers_count") or 0),
                    updated_at=item.get("updated_at"),
                )
            )

    return repos


def parse_semantic_scholar_search(text: str) -> List[Paper]:
    data = json.loads(text)
    papers: List[Paper] = []

    for item in data.get("data", []):
        title = _clean_text(item.get("title"))
        url = _clean_text(item.get("url"))
        external_ids = item.get("externalIds") or {}
        if not url and external_ids.get("ArXiv"):
            url = f"https://arxiv.org/abs/{external_ids['ArXiv']}"
        abstract = _clean_text(item.get("abstract"))
        year = item.get("year")
        if title and url:
            papers.append(
                Paper(
                    title=title,
                    abstract=abstract,
                    url=url,
                    source="semantic_scholar",
                    year=year if isinstance(year, int) else None,
                )
            )

    return papers


def search_arxiv(topic: str, max_results: int = 10) -> List[Paper]:
    query = urllib.parse.quote(f'all:"{topic}"')
    url = (
        "https://export.arxiv.org/api/query"
        f"?search_query={query}&start=0&max_results={max_results}"
        "&sortBy=submittedDate&sortOrder=descending"
    )
    return parse_arxiv_feed(_fetch_text(url))


def search_openalex(topic: str, max_results: int = 10) -> List[Paper]:
    params = urllib.parse.urlencode(
        {
            "search": topic,
            "per-page": max_results,
            "sort": "publication_date:desc",
        }
    )
    return parse_openalex_works(_fetch_text(f"https://api.openalex.org/works?{params}"))


def search_semantic_scholar(topic: str, max_results: int = 10) -> List[Paper]:
    params = urllib.parse.urlencode(
        {
            "query": topic,
            "limit": max_results,
            "fields": "title,abstract,url,year,externalIds",
        }
    )
    return parse_semantic_scholar_search(
        _fetch_text(f"https://api.semanticscholar.org/graph/v1/paper/search?{params}")
    )


def search_github(topic: str, max_results: int = 8) -> List[CodeRepository]:
    params = urllib.parse.urlencode(
        {
            "q": f"{topic} in:name,description,readme",
            "sort": "updated",
            "order": "desc",
            "per_page": max_results,
        }
    )
    return parse_github_repositories(_fetch_text(f"https://api.github.com/search/repositories?{params}"))


def code_repositories_as_papers(repos: List[CodeRepository]) -> List[Paper]:
    papers: List[Paper] = []
    for repo in repos:
        papers.append(
            Paper(
                title=f"Code candidate: {repo.name}",
                abstract=(
                    f"{repo.description or 'No description provided.'} "
                    f"GitHub repository with {repo.stars} stars; updated at {repo.updated_at or 'unknown'}."
                ),
                url=repo.url,
                source="github",
                year=None,
                code_url=repo.url,
            )
        )
    return papers


def filter_relevant_repositories(topic: str, repos: List[CodeRepository]) -> List[CodeRepository]:
    topic_terms = {
        term
        for term in re.findall(r"[a-z0-9]+", topic.lower())
        if len(term) >= 4 and term not in {"with", "deep", "learning", "image"}
    }
    if not topic_terms:
        return repos

    filtered: List[CodeRepository] = []
    for repo in repos:
        text = _clean_text(f"{repo.name} {repo.description}").lower()
        repo_terms = set(re.findall(r"[a-z0-9]+", text))
        overlap = topic_terms.intersection(repo_terms)
        phrase_hit = topic.lower() in text
        if phrase_hit or len(overlap) >= min(2, len(topic_terms)):
            filtered.append(repo)

    return filtered


def attach_code_links(papers: List[Paper], repos: List[CodeRepository]) -> List[Paper]:
    if not repos:
        return papers

    repo_terms = [(repo, set(_clean_text(f"{repo.name} {repo.description}").lower().split())) for repo in repos]
    linked: List[Paper] = []

    for paper in papers:
        paper_terms = set(_clean_text(f"{paper.title} {paper.abstract}").lower().split())
        best_repo = None
        best_score = 0
        for repo, terms in repo_terms:
            score = len(paper_terms.intersection(terms))
            if score > best_score:
                best_repo = repo
                best_score = score

        if best_repo and best_score >= 2:
            linked.append(
                Paper(
                    title=paper.title,
                    abstract=paper.abstract,
                    url=paper.url,
                    source=paper.source,
                    year=paper.year,
                    code_url=best_repo.url,
                )
            )
        else:
            linked.append(paper)

    return linked


def _dedupe_papers(papers: List[Paper]) -> List[Paper]:
    seen = set()
    unique: List[Paper] = []
    for paper in papers:
        key = paper.url.lower()
        if key not in seen:
            seen.add(key)
            unique.append(paper)
    return unique


def search_web(topic: str, max_papers: int = 20, max_repos: int = 8) -> List[Paper]:
    papers: List[Paper] = []
    errors = []

    for search_fn in (search_arxiv, search_openalex, search_semantic_scholar):
        try:
            papers.extend(search_fn(topic, max_results=max(1, max_papers // 2)))
        except (HTTPError, URLError, TimeoutError, ET.ParseError, json.JSONDecodeError, OSError) as exc:
            errors.append(f"{search_fn.__name__}: {exc}")

    repos: List[CodeRepository] = []
    try:
        repos = search_github(topic, max_results=max_repos)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        errors.append(f"search_github: {exc}")

    linked = _dedupe_papers(papers)
    relevant_repos = filter_relevant_repositories(topic, repos)
    if relevant_repos:
        linked.extend(code_repositories_as_papers(relevant_repos))
        linked = _dedupe_papers(linked)
    if not linked and errors:
        raise RuntimeError("; ".join(errors))
    return linked[:max_papers]
