from copy import deepcopy

import pytest

from lab.config import load_policy
from lab.gate import REQUIRED_METRICS, decide
from lab.drift import psi


BASE = dict(n=15, judge_coverage=.9, json_valid_rate=1, score=.96,
            tool_error_rate=0, p95_latency_ms=100, cost_per_item_usd=.01)


@pytest.mark.parametrize("key", REQUIRED_METRICS)
@pytest.mark.parametrize("side", [0, 1])
def test_missing_evidence_precedes_quality_failure(key, side):
    pair = [deepcopy(BASE), dict(BASE, score=0)]
    pair[side][key] = None
    result = decide(*pair, load_policy())
    assert result["decision"] == "INCONCLUSIVE"
    assert key in " ".join(result["reasons"])


def test_inclusive_thresholds_and_relative_regression():
    candidate = dict(BASE, score=.94, json_valid_rate=.95, tool_error_rate=.05,
                     p95_latency_ms=130, cost_per_item_usd=.02)
    assert decide(BASE, candidate, load_policy())["decision"] == "PASS"
    candidate["score"] = .93
    result = decide(BASE, candidate, load_policy())
    assert result["decision"] == "FAIL"
    assert [c["name"] for c in result["checks"] if not c["ok"]] == ["score_drop"]


def test_psi_missing_category():
    a, b = {"x": 1}, {"y": 1}
    assert psi(a, a) == 0
    assert psi(a, b) == psi(b, a) > .2
