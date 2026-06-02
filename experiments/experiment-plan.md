# Experiment Plan

Topic: light field super resolution mamba

## Guardrails

- Do not run training commands unless `--approve-run` is provided.
- Record dataset, commit hash, environment, command, metric, and failure logs.
- Treat generated analysis as a draft until citations and results are verified.

## Candidate Baselines

### Light Field Image Super-Resolution with State Space Models

- Score: 18.00
- Code: https://github.com/example/light-field-ssm
- First task: inspect README, dependencies, dataset links, and evaluation command.
- Suggested command: `python scripts/inspect_repo.py`

### Mamba for Efficient Visual Reconstruction

- Score: 7.50
- Code: https://github.com/example/mamba-reconstruction
- First task: inspect README, dependencies, dataset links, and evaluation command.
- Suggested command: `python scripts/inspect_repo.py`

### Wireless Semantic Communication Survey

- Score: 1.00
- Code: not found
- First task: inspect README, dependencies, dataset links, and evaluation command.
- Suggested command: `python scripts/inspect_repo.py`

## Next Experiments

1. Reproduce the strongest baseline on a small validation split.
2. Log PSNR, SSIM, runtime, parameter count, and memory usage.
3. Propose one small architecture or training change after the baseline is stable.
