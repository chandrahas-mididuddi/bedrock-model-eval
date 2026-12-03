"""Scoring. Two independent signals, combined with stated weights:

1. Deterministic checks (weight 0.4): keyword coverage — the fraction
   of the case's expected keywords present in the answer — plus hard
   checks (non-empty, within the word limit). No model involved, fully
   reproducible.
2. LLM-as-judge (weight 0.6): a judge model scores the answer 0-1 on
   correctness and completeness for the case. When the client is the
   offline mock, the judge is a keyword heuristic instead, and it is
   labelled as such — a heuristic judge is not a real judge, and the
   report says so.

Quality score = 0.4 * keyword coverage + 0.6 * judge score.
"""

from __future__ import annotations

JUDGE_WEIGHT = 0.6
KEYWORD_WEIGHT = 0.4


def keyword_coverage(response: str, expected_keywords: list[str]) -> float:
    if not expected_keywords:
        return 1.0
    text = response.lower()
    found = sum(1 for keyword in expected_keywords if keyword.lower() in text)
    return round(found / len(expected_keywords), 4)


def deterministic_checks(response: str, case_max_words: int) -> bool:
    if not response or not response.strip():
        return False
    if len(response.split()) > case_max_words:
        return False
    return True


def heuristic_judge_score(response: str, expected_keywords: list[str]) -> float:
    """Offline stand-in for the LLM judge. It is the same keyword
    coverage, rescaled — honest about what it is, and never presented
    as a real judge score."""
    return keyword_coverage(response, expected_keywords)


def judge_prompt(case_prompt: str, response: str, expected_keywords: list[str]) -> str:
    keywords = ", ".join(expected_keywords)
    return (
        "Score the answer below from 0 to 1 on correctness and completeness.\n"
        f"Question: {case_prompt}\n"
        f"Answer: {response}\n"
        f"A good answer covers these points: {keywords}\n"
        "Reply with a single number between 0 and 1, nothing else."
    )


def quality_score(keyword: float, judge: float) -> float:
    return round(KEYWORD_WEIGHT * keyword + JUDGE_WEIGHT * judge, 4)
