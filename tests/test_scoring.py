from bedrock_eval.scoring import (
    deterministic_checks,
    heuristic_judge_score,
    keyword_coverage,
    quality_score,
)


def test_keyword_coverage_full():
    assert keyword_coverage("alpha beta gamma", ["alpha", "beta", "gamma"]) == 1.0


def test_keyword_coverage_partial():
    assert keyword_coverage("alpha beta", ["alpha", "beta", "gamma"]) == 0.6667


def test_keyword_coverage_empty_expected():
    assert keyword_coverage("anything", []) == 1.0


def test_keyword_coverage_case_insensitive():
    assert keyword_coverage("Alpha BETA", ["alpha", "beta"]) == 1.0


def test_deterministic_checks_empty_fails():
    assert deterministic_checks("", 300) is False
    assert deterministic_checks("   ", 300) is False


def test_deterministic_checks_word_limit():
    assert deterministic_checks("word " * 301, 300) is False
    assert deterministic_checks("word " * 10, 300) is True


def test_quality_score_weights():
    # 0.4 * 1.0 + 0.6 * 0.5 = 0.7
    assert quality_score(1.0, 0.5) == 0.7
    assert quality_score(0.0, 0.0) == 0.0


def test_heuristic_judge_matches_coverage():
    response = "alpha beta"
    assert heuristic_judge_score(response, ["alpha", "beta", "gamma"]) == 0.6667
