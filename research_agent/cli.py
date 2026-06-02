import argparse
import sys
from pathlib import Path
from typing import List, Optional

from .experiment import build_experiment_plan
from .llm_client import ChatClient, LLMConfig
from .ranking import rank_papers
from .report import write_scout_report
from .safety import ExecutionGate
from .search import search_web
from .sources import fixture_papers


DEFAULT_KEYWORDS = [
    "light field",
    "super resolution",
    "mamba",
    "state space",
    "psnr",
    "ssim",
    "semantic communication",
    "channel estimation",
]


def _parse_keywords(raw: Optional[str]) -> List[str]:
    if not raw:
        return DEFAULT_KEYWORDS
    return [item.strip() for item in raw.split(",") if item.strip()]


def _maybe_llm_note(topic: str, ranked_count: int) -> str:
    client = ChatClient(LLMConfig.from_env())
    if not client.available():
        return "LLM note skipped: no API key configured."

    try:
        return client.complete(
            "You are a cautious research assistant. Keep claims verifiable.",
            (
                f"Topic: {topic}\n"
                f"Ranked paper count: {ranked_count}\n"
                "Give a short plan for what the researcher should inspect next."
            ),
        )
    except RuntimeError as exc:
        return f"LLM note failed: {exc}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="research-agent")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scout = subparsers.add_parser("scout", help="Rank candidate papers and write a scout report.")
    scout.add_argument("--topic", required=True)
    scout.add_argument("--keywords")
    scout.add_argument("--output-dir", default="reports")
    scout.add_argument("--approve-run", action="store_true")
    scout.add_argument("--with-llm", action="store_true")
    scout.add_argument("--source", choices=["web", "fixture"], default="web")
    scout.add_argument("--max-papers", type=int, default=20)
    scout.add_argument("--max-repos", type=int, default=8)

    plan = subparsers.add_parser("plan-experiment", help="Create a safety-gated experiment plan.")
    plan.add_argument("--topic", required=True)
    plan.add_argument("--keywords")
    plan.add_argument("--output-dir", default="experiments")

    run = subparsers.add_parser("run-command", help="Evaluate whether a command is safe to run.")
    run.add_argument("command_text")
    run.add_argument("--approve-run", action="store_true")

    return parser


def _load_papers(source: str, topic: str, max_papers: int, max_repos: int):
    if source == "fixture":
        return fixture_papers(), "fixture data"

    try:
        papers = search_web(topic, max_papers=max_papers, max_repos=max_repos)
    except RuntimeError as exc:
        return fixture_papers(), f"web search failed; fell back to fixture data: {exc}"

    if not papers:
        return fixture_papers(), "web search returned no papers; fell back to fixture data"

    return papers, "web search"


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "scout":
        papers, source_note = _load_papers(args.source, args.topic, args.max_papers, args.max_repos)
        ranked = rank_papers(papers, args.topic, _parse_keywords(args.keywords))
        llm_note = _maybe_llm_note(args.topic, len(ranked)) if args.with_llm else None
        output = write_scout_report(
            ranked,
            topic=args.topic,
            output_dir=Path(args.output_dir),
            approved_for_training=args.approve_run,
            llm_note=llm_note,
            source_note=source_note,
        )
        print(f"Wrote {output}")
        if llm_note:
            print(llm_note)
        return 0

    if args.command == "plan-experiment":
        ranked = rank_papers(fixture_papers(), args.topic, _parse_keywords(args.keywords))
        output = build_experiment_plan(ranked, topic=args.topic, output_dir=Path(args.output_dir))
        print(f"Wrote {output}")
        return 0

    if args.command == "run-command":
        decision = ExecutionGate(approved=args.approve_run).evaluate(args.command_text)
        print(decision.reason)
        return 0 if decision.allowed else 2

    parser.print_help(sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
