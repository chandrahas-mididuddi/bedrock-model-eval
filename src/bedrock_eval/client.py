"""Bedrock client with an offline mock fallback.

``BedrockClient`` talks to the Bedrock runtime ``converse`` API. It is
only used when AWS credentials are available; otherwise ``build_client``
returns ``MockBedrockClient`` and the whole eval runs offline. The mock
is deterministic: the same (model, prompt) always returns the same
response, with a quality level that depends on the model tier. That is
what makes the demo numbers reproducible — and it is why the README
labels every mock number as a demo number.

The mock tiers:
- frontier models answer with all expected keywords.
- balanced models answer with most of them.
- cheap models answer with some of them.

That is a stand-in for real model behaviour, not a measurement of it.
When real credentials exist, the same runner measures the real thing.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass


@dataclass
class ModelResponse:
    content: str
    input_tokens: int
    output_tokens: int
    latency_ms: float


def _tokens(text: str) -> int:
    return max(1, len(text) // 4)


class MockBedrockClient:
    """Deterministic canned responses. Quality depends on the model tier,
    so the report has something real to compare — but the numbers are
    demo numbers, labelled as such everywhere they appear."""

    def __init__(self, tiers: dict[str, str], latency_ms: dict[str, float] | None = None):
        self.tiers = tiers  # model id -> tier name
        self.latency_ms = latency_ms or {}

    def invoke(self, model: str, prompt: str, expected_keywords: list[str]) -> ModelResponse:
        tier = self.tiers.get(model, "cheap")
        if tier == "frontier":
            keywords = expected_keywords
        elif tier == "balanced":
            keywords = expected_keywords[: max(1, len(expected_keywords) * 3 // 4)]
        else:
            keywords = expected_keywords[: max(1, len(expected_keywords) // 2)]
        body = " ".join(keywords)
        if not body:
            body = f"[{model}] answer to the prompt."
        content = f"[{model}] {body}"
        latency = self.latency_ms.get(model, 500.0)
        return ModelResponse(
            content=content,
            input_tokens=_tokens(prompt),
            output_tokens=_tokens(content),
            latency_ms=latency,
        )


class BedrockClient:
    def __init__(self, region: str = "us-east-1"):
        import boto3

        self._client = boto3.client("bedrock-runtime", region_name=region)

    def invoke(self, model: str, prompt: str, expected_keywords: list[str]) -> ModelResponse:
        started = time.perf_counter()
        response = self._client.converse(
            modelId=model,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
        )
        latency_ms = (time.perf_counter() - started) * 1000
        content = response["output"]["message"]["content"][0]["text"]
        usage = response.get("usage", {})
        return ModelResponse(
            content=content,
            input_tokens=int(usage.get("inputTokens") or _tokens(prompt)),
            output_tokens=int(usage.get("outputTokens") or _tokens(content)),
            latency_ms=round(latency_ms, 2),
        )


def build_client(tiers: dict[str, str], region: str = "us-east-1"):
    """Use the real Bedrock client when credentials exist; otherwise fall
    back to the mock. The caller can tell which one it got from the
    returned object's type."""
    try:
        import boto3
        from botocore.exceptions import NoCredentialsError

        session = boto3.Session()
        if session.get_credentials() is None:
            raise NoCredentialsError()
        return BedrockClient(region)
    except Exception:  # noqa: BLE001 - any credential problem means offline mode
        return MockBedrockClient(tiers)
