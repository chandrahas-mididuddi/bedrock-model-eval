from bedrock_eval.client import MockBedrockClient


def test_mock_frontier_covers_all_keywords():
    client = MockBedrockClient({"frontier-large": "frontier"})
    resp = client.invoke("frontier-large", "prompt", ["alpha", "beta", "gamma"])
    assert "alpha" in resp.content and "beta" in resp.content and "gamma" in resp.content


def test_mock_cheap_covers_fewer_keywords():
    client = MockBedrockClient({"cheap-small": "cheap"})
    resp = client.invoke("cheap-small", "prompt", ["alpha", "beta", "gamma", "delta"])
    covered = sum(1 for kw in ["alpha", "beta", "gamma", "delta"] if kw in resp.content)
    assert covered == 2


def test_mock_is_deterministic():
    client = MockBedrockClient({"cheap-small": "cheap"})
    first = client.invoke("cheap-small", "prompt", ["alpha", "beta"])
    second = client.invoke("cheap-small", "prompt", ["alpha", "beta"])
    assert first.content == second.content


def test_mock_tokens_and_latency():
    client = MockBedrockClient({"cheap-small": "cheap"}, latency_ms={"cheap-small": 123.0})
    resp = client.invoke("cheap-small", "a" * 40, ["alpha"])
    assert resp.input_tokens == 10
    assert resp.latency_ms == 123.0
