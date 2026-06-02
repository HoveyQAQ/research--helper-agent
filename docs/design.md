# Research Agent MVP Design

## Goal

Build a local, safety-gated research assistant for one-month API-intensive research work. The first version focuses on scouting papers, finding code candidates, ranking reproducibility, and generating experiment plans.

## Non-Goals

- No unsupervised long-running training.
- No automatic deletion or repository modification.
- No claims that generated summaries are verified scientific results.

## Architecture

- `research_agent.models`: shared dataclasses for papers, rankings, and execution decisions.
- `research_agent.ranking`: deterministic ranking so the project works without an API key.
- `research_agent.llm_client`: OpenAI-compatible chat client for Xiaomi MiMo or another compatible endpoint.
- `research_agent.safety`: explicit approval gate for training-like commands.
- `research_agent.report`: Markdown reports that preserve topic, ranking, links, and approval state.
- `research_agent.experiment`: experiment-plan writer with guardrails.
- `research_agent.cli`: user-facing command line interface.

## Safety Model

The agent may automatically read, rank, summarize, and write reports. It must not run training-like commands unless the user supplies `--approve-run`. Future repository cloning, dataset download, GPU jobs, or code-writing actions should use the same approval pattern.

