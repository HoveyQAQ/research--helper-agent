from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class Paper:
    title: str
    abstract: str
    url: str
    source: str
    year: Optional[int] = None
    code_url: Optional[str] = None


@dataclass(frozen=True)
class RankedPaper:
    paper: Paper
    score: float
    reasons: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class CodeRepository:
    name: str
    url: str
    description: str
    stars: int = 0
    updated_at: Optional[str] = None


@dataclass(frozen=True)
class ExecutionDecision:
    allowed: bool
    reason: str
