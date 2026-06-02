from pathlib import Path
from typing import List

from .models import RankedPaper


def build_experiment_plan(ranked_papers: List[RankedPaper], topic: str, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "experiment-plan.md"
    top = ranked_papers[:3]

    lines = [
        "# Experiment Plan",
        "",
        f"Topic: {topic}",
        "",
        "## Guardrails",
        "",
        "- Do not run training commands unless `--approve-run` is provided.",
        "- Record dataset, commit hash, environment, command, metric, and failure logs.",
        "- Treat generated analysis as a draft until citations and results are verified.",
        "",
        "## Candidate Baselines",
        "",
    ]

    for item in top:
        paper = item.paper
        lines.extend(
            [
                f"### {paper.title}",
                "",
                f"- Score: {item.score:.2f}",
                f"- Code: {paper.code_url or 'not found'}",
                "- First task: inspect README, dependencies, dataset links, and evaluation command.",
                "- Suggested command: `python scripts/inspect_repo.py`",
                "",
            ]
        )

    lines.extend(
        [
            "## Next Experiments",
            "",
            "1. Reproduce the strongest baseline on a small validation split.",
            "2. Log PSNR, SSIM, runtime, parameter count, and memory usage.",
            "3. Propose one small architecture or training change after the baseline is stable.",
            "",
        ]
    )

    path.write_text("\n".join(lines), encoding="utf-8")
    return path

