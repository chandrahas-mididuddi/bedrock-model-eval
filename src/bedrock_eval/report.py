"""Reporting. Aggregates the results file into per-task-type summaries
and a readable Markdown report. The winner per task type is the model
with the highest mean quality; cost is shown next to it so the reader
can see what the win costs.
"""

from __future__ import annotations

from collections import defaultdict

from .models import EvalResult, TaskTypeSummary


def summarize(results: list[EvalResult]) -> list[TaskTypeSummary]:
    grouped: dict[tuple[str, str], list[EvalResult]] = defaultdict(list)
    for result in results:
        grouped[(result.task_type, result.model)].append(result)
    summaries: list[TaskTypeSummary] = []
    for (task_type, model), group in sorted(grouped.items()):
        n = len(group)
        summaries.append(TaskTypeSummary(
            task_type=task_type,
            model=model,
            cases=n,
            mean_quality=round(sum(r.quality_score for r in group) / n, 4),
            mean_cost_usd=round(sum(r.cost_usd for r in group) / n, 6),
            mean_latency_ms=round(sum(r.latency_ms for r in group) / n, 2),
        ))
    return summaries


def winner_per_task_type(summaries: list[TaskTypeSummary]) -> dict[str, TaskTypeSummary]:
    winners: dict[str, TaskTypeSummary] = {}
    for summary in summaries:
        current = winners.get(summary.task_type)
        if current is None or summary.mean_quality > current.mean_quality:
            winners[summary.task_type] = summary
    return winners


def render_markdown(
    summaries: list[TaskTypeSummary],
    winners: dict[str, TaskTypeSummary],
    is_mock: bool,
) -> str:
    lines = ["# Bedrock model eval report", ""]
    if is_mock:
        lines.append(
            "> Demo numbers: this run used the offline mock client (no AWS "
            "credentials were available), so the quality differences reflect "
            "the mock tiers, not measured model behaviour. The method — same "
            "prompts, same scoring, cost and latency per task — is the real "
            "thing; the numbers are not."
        )
    else:
        lines.append(
            "> Live run against Amazon Bedrock. Scores are measured, not mocked."
        )
    lines.append("")
    task_types = sorted({s.task_type for s in summaries})
    for task_type in task_types:
        lines.append(f"## {task_type}")
        lines.append("")
        lines.append("| model | mean quality | mean cost / task | mean latency |")
        lines.append("| --- | --- | --- | --- |")
        for summary in sorted(
            (s for s in summaries if s.task_type == task_type),
            key=lambda s: s.mean_quality,
            reverse=True,
        ):
            star = " **winner**" if winners[task_type].model == summary.model else ""
            lines.append(
                f"| {summary.model}{star} | {summary.mean_quality:.3f} | "
                f"${summary.mean_cost_usd:.6f} | {summary.mean_latency_ms:.0f} ms |"
            )
        lines.append("")
    lines.append("## Reading this")
    lines.append("")
    lines.append(
        "Quality is 0.4 * keyword coverage + 0.6 * judge score. Cost is the "
        "priced cost of the actual tokens used, per task. A model that wins "
        "on quality but costs ten times as much is not automatically the "
        "right choice — the table shows both so the trade-off is visible."
    )
    lines.append("")
    return "\n".join(lines)
