"""CLI.

python -m bedrock_eval.cli run --models frontier-large,balanced-mid,cheap-small
python -m bedrock_eval.cli report
"""

from __future__ import annotations

import argparse
from pathlib import Path

from .report import render_markdown, summarize, winner_per_task_type
from .runner import EvalRunner

DEFAULT_CONFIG = Path("config/models.yaml")
DEFAULT_EVAL_SET = Path("data/eval_sets/general.json")
DEFAULT_RESULTS = Path("data/results.jsonl")
DEFAULT_REPORT = Path("data/report.md")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bedrock-eval")
    sub = parser.add_subparsers(dest="command", required=True)

    run_parser = sub.add_parser("run", help="run the eval set across models")
    run_parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    run_parser.add_argument("--eval-set", default=str(DEFAULT_EVAL_SET))
    run_parser.add_argument("--results", default=str(DEFAULT_RESULTS))
    run_parser.add_argument("--models", default=None, help="comma-separated model ids")

    report_parser = sub.add_parser("report", help="render the report from results")
    report_parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    report_parser.add_argument("--eval-set", default=str(DEFAULT_EVAL_SET))
    report_parser.add_argument("--results", default=str(DEFAULT_RESULTS))
    report_parser.add_argument("--report", default=str(DEFAULT_REPORT))

    args = parser.parse_args(argv)

    if args.command == "run":
        models = args.models.split(",") if args.models else None
        runner = EvalRunner(Path(args.config), Path(args.eval_set), Path(args.results))
        results = runner.run(models)
        mode = "mock (offline demo)" if runner.is_mock else "live Bedrock"
        print(f"ran {len(results)} evals across {len(set(r.model for r in results))} models [{mode}]")
        print(f"results: {args.results}")
        return 0

    runner = EvalRunner(Path(args.config), Path(args.eval_set), Path(args.results))
    results = EvalRunner.load_results(Path(args.results))
    summaries = summarize(results)
    winners = winner_per_task_type(summaries)
    report = render_markdown(summaries, winners, is_mock=runner.is_mock)
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(report)
    print(f"report: {args.report}")
    for task_type, winner in sorted(winners.items()):
        print(f"  {task_type}: {winner.model} (quality {winner.mean_quality:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
