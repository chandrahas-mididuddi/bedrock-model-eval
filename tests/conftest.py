from pathlib import Path

import pytest

from bedrock_eval.client import MockBedrockClient
from bedrock_eval.runner import EvalRunner

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = PROJECT_ROOT / "config" / "models.yaml"
EVAL_SET = PROJECT_ROOT / "data" / "eval_sets" / "general.json"


@pytest.fixture()
def runner(tmp_path):
    return EvalRunner(
        CONFIG,
        EVAL_SET,
        tmp_path / "results.jsonl",
        client=MockBedrockClient({
            "cheap-small": "cheap",
            "balanced-mid": "balanced",
            "frontier-large": "frontier",
        }),
    )
