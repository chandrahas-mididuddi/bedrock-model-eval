import json

from bedrock_eval.runner import EvalRunner
from tests.conftest import CONFIG, EVAL_SET


def test_runner_runs_all_cases_and_models(runner):
    results = runner.run()
    assert len(results) == 24 * 3  # 24 cases, 3 models
    assert {r.model for r in results} == {"cheap-small", "balanced-mid", "frontier-large"}


def test_runner_writes_results_file(runner, tmp_path):
    runner.run()
    lines = (tmp_path / "results.jsonl").read_text().splitlines()
    assert len(lines) == 72
    record = json.loads(lines[0])
    assert "quality_score" in record
    assert "cost_usd" in record


def test_frontier_scores_highest_on_quality(runner):
    results = runner.run()
    mean_by_model = {}
    for model in ("cheap-small", "balanced-mid", "frontier-large"):
        scores = [r.quality_score for r in results if r.model == model]
        mean_by_model[model] = sum(scores) / len(scores)
    assert mean_by_model["frontier-large"] == 1.0
    assert mean_by_model["balanced-mid"] > mean_by_model["cheap-small"]


def test_cheap_is_cheapest(runner):
    results = runner.run()
    mean_cost = {}
    for model in ("cheap-small", "balanced-mid", "frontier-large"):
        costs = [r.cost_usd for r in results if r.model == model]
        mean_cost[model] = sum(costs) / len(costs)
    assert mean_cost["cheap-small"] < mean_cost["balanced-mid"] < mean_cost["frontier-large"]


def test_results_reload(runner, tmp_path):
    runner.run()
    reloaded = EvalRunner.load_results(tmp_path / "results.jsonl")
    assert len(reloaded) == 72
    assert reloaded[0].case_id == runner.cases[0].case_id


def test_unknown_model_rejected(runner):
    try:
        runner.run(models=["not-a-model"])
    except ValueError as exc:
        assert "unknown model" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_all_checks_pass_for_mock(runner):
    results = runner.run()
    assert all(r.checks_passed for r in results)


def test_cli_run_and_report(tmp_path, monkeypatch):
    from bedrock_eval.cli import main

    monkeypatch.chdir(tmp_path)
    results_path = tmp_path / "results.jsonl"
    report_path = tmp_path / "report.md"
    exit_code = main([
        "run",
        "--config", str(CONFIG),
        "--eval-set", str(EVAL_SET),
        "--results", str(results_path),
    ])
    assert exit_code == 0
    assert results_path.exists()
    exit_code = main([
        "report",
        "--config", str(CONFIG),
        "--eval-set", str(EVAL_SET),
        "--results", str(results_path),
        "--report", str(report_path),
    ])
    assert exit_code == 0
    report = report_path.read_text()
    assert "frontier-large" in report
    assert "Demo numbers" in report
