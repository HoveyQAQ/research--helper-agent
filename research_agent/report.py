from datetime import datetime
from pathlib import Path
from typing import List

from .models import RankedPaper


def write_scout_report(
    ranked_papers: List[RankedPaper],
    topic: str,
    output_dir: Path,
    approved_for_training: bool,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    output_path = output_dir / f"scout-report-{stamp}.md"
    status = "APPROVED" if approved_for_training else "NOT APPROVED"

    lines = [
        "# Research Scout Report",
        "",
        f"Topic: {topic}",
        f"Generated at: {datetime.now().isoformat(timespec='seconds')}",
        f"Training execution: {status}",
        "",
        "## Ranked Papers",
        "",
    ]

    for index, item in enumerate(ranked_papers, start=1):
        paper = item.paper
        lines.extend(
            [
                f"### {index}. {paper.title}",
                "",
                f"- Score: {item.score:.2f}",
                f"- Source: {paper.source}",
                f"- Year: {paper.year or 'unknown'}",
                f"- Paper: {paper.url}",
                f"- Code: {paper.code_url or 'not found'}",
                f"- Reasons: {', '.join(item.reasons) or 'none'}",
                "",
                paper.abstract.strip(),
                "",
            ]
        )

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path

