from bedrock_eval.models import EvalResult
from bedrock_eval.report import render_markdown, summarize, winner_per_task_type


def _result(task_type, model, quality, cost=0.001, latency=100.0):
    return EvalResult(
        case_id="c1", task_type=task_type, model=model, response="r",
        keyword_coverage=quality, judge_score=quality, quality_score=quality,
        checks_passed=True, latency_ms=latency,
        input_tokens=10, output_tokens=5, cost_usd=cost,
    )


def test_summarize_groups_by_task_and_model():
    results = [
        _result("summarization", "cheap-small", 0.5),
        _result("summarization", "cheap-small", 0.7),
        _result("summarization", "frontier-large", 1.0),
    ]
    summaries = summarize(results)
    by_key = {(s.task_type, s.model): s for s in summaries}
    assert by_key[("summarization", "cheap-small")].mean_quality == 0.6
    assert by_key[("summarization", "cheap-small")].cases == 2
    assert by_key[("summarization", "frontier-large")].mean_quality == 1.0


def test_winner_is_highest_quality():
    results = [
        _result("extraction", "cheap-small", 0.5),
        _result("extraction", "frontier-large", 1.0),
        _result("extraction", "balanced-mid", 0.75),
    ]
    winners = winner_per_task_type(summarize(results))
    assert winners["extraction"].model == "frontier-large"


def test_report_marks_demo_numbers():
    results = [_result("summarization", "cheap-small", 0.5)]
    summaries = summarize(results)
    report = render_markdown(summaries, winner_per_task_type(summaries), is_mock=True)
    assert "Demo numbers" in report
    assert "cheap-small" in report
    assert "winner" in report


def test_report_live_mode_labels_live():
    results = [_result("summarization", "cheap-small", 0.5)]
    summaries = summarize(results)
    report = render_markdown(summaries, winner_per_task_type(summaries), is_mock=False)
    assert "Live run" in report
    assert "Demo numbers" not in report
