from .models import ExecutionDecision


class ExecutionGate:
    TRAINING_MARKERS = (
        " train.py",
        "train.py",
        " --epochs",
        "torchrun",
        "accelerate launch",
        "deepspeed",
        "python -m torch.distributed",
    )

    def __init__(self, approved: bool):
        self.approved = approved

    def evaluate(self, command: str) -> ExecutionDecision:
        lowered = f" {command.strip().lower()} "
        looks_like_training = any(marker in lowered for marker in self.TRAINING_MARKERS)

        if looks_like_training and not self.approved:
            return ExecutionDecision(
                allowed=False,
                reason="Training or high-cost experiment command requires --approve-run.",
            )

        if looks_like_training:
            return ExecutionDecision(allowed=True, reason="Approved training command.")

        return ExecutionDecision(allowed=True, reason="Allowed read-only or low-cost command.")

