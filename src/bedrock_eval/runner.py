"""The eval runner: same prompts, every model, one results file.

For each (case, model) pair the runner invokes the model, scores the
answer, and appends one JSONL record. The results file is the source of
truth for the report — the report never re-runs anything.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from .client import BedrockClient, MockBedrockClient, build_client
from .models import EvalCase, EvalResult
from .scoring import (
    deterministic_checks,
    heuristic_judge_score,
    judge_prompt,
    keyword_coverage,
    quality_score,
)


class EvalRunner:
    def __init__(
        self,
        config_path: Path,
        eval_set_path: Path,
        results_path: Path,
        client=None,
        judge_model: str | None = None,
    ):
        with Path(config_path).open() as fh:
            config = yaml.safe_load(fh)
        self.models = config["models"]  # model id -> {tier, price_in_per_1k, price_out_per_1k}
        self.tiers = {model: info["tier"] for model, info in self.models.items()}
        self.judge_model = judge_model or config.get("judge_model")
        with Path(eval_set_path).open() as fh:
            cases_data = json.load(fh)
        self.cases = [EvalCase.model_validate(c) for c in cases_data["cases"]]
        self.results_path = Path(results_path)
        self.client = client or build_client(self.tiers)
        self.is_mock = isinstance(self.client, MockBedrockClient)

    def _cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        info = self.models[model]
        return round(
            (input_tokens * info["price_in_per_1k"] + output_tokens * info["price_out_per_1k"])
            / 1000,
            6,
        )

    def _judge(self, case: EvalCase, response: str) -> float:
        if self.is_mock or not self.judge_model:
            return heuristic_judge_score(response, case.expected_keywords)
        prompt = judge_prompt(case.prompt, response, case.expected_keywords)
        judged = self.client.invoke(self.judge_model, prompt, [])
        try:
            score = float(judged.content.strip().split()[0])
        except (ValueError, IndexError):
            return heuristic_judge_score(response, case.expected_keywords)
        return max(0.0, min(1.0, score))

    def run(self, models: list[str] | None = None) -> list[EvalResult]:
        models = models or sorted(self.models)
        results: list[EvalResult] = []
        for case in self.cases:
            for model in models:
                if model not in self.models:
                    raise ValueError(f"unknown model {model!r}")
                response = self.client.invoke(model, case.prompt, case.expected_keywords)
                coverage = keyword_coverage(response.content, case.expected_keywords)
                judge = self._judge(case, response.content)
                results.append(EvalResult(
                    case_id=case.case_id,
                    task_type=case.task_type,
                    model=model,
                    response=response.content,
                    keyword_coverage=coverage,
                    judge_score=judge,
                    quality_score=quality_score(coverage, judge),
                    checks_passed=deterministic_checks(response.content, case.max_words),
                    latency_ms=response.latency_ms,
                    input_tokens=response.input_tokens,
                    output_tokens=response.output_tokens,
                    cost_usd=self._cost(model, response.input_tokens, response.output_tokens),
                ))
        self.results_path.parent.mkdir(parents=True, exist_ok=True)
        with self.results_path.open("w") as fh:
            for result in results:
                fh.write(result.model_dump_json() + "\n")
        return results

    @classmethod
    def load_results(cls, results_path: Path) -> list[EvalResult]:
        results = []
        with Path(results_path).open() as fh:
            for line in fh:
                if line.strip():
                    results.append(EvalResult.model_validate_json(line))
        return results
