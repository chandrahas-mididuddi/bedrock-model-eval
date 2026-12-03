"""Models. An eval case is a prompt plus the things a good answer must
contain. Scores are always per case, per model, so the report can say
which model wins on which kind of task — not just which model is best
on average.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    case_id: str
    task_type: str  # summarization | extraction | classification | explanation
    prompt: str
    expected_keywords: list[str] = Field(default_factory=list)
    max_words: int = 300


class EvalResult(BaseModel):
    case_id: str
    task_type: str
    model: str
    response: str
    keyword_coverage: float
    judge_score: float
    quality_score: float
    checks_passed: bool
    latency_ms: float
    input_tokens: int
    output_tokens: int
    cost_usd: float


class TaskTypeSummary(BaseModel):
    task_type: str
    model: str
    cases: int
    mean_quality: float
    mean_cost_usd: float
    mean_latency_ms: float
