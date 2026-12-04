from app.modules.compare.service import _normalize, _weighted_overall


def test_normalize_higher_is_better():
    assert _normalize(50, 100, True) == 50.0
    assert _normalize(100, 100, True) == 100.0


def test_normalize_lower_is_better():
    assert _normalize(10, 5, False) == 50.0
    assert _normalize(5, 5, False) == 100.0


def test_normalize_never_exceeds_100():
    assert _normalize(150, 100, True) == 100.0


def test_weighted_overall_uses_present_buckets_only():
    weights = {"performance": 0.4, "camera": 0.3, "battery": 0.3}
    score = _weighted_overall({"performance": 80, "camera": 60}, weights)
    assert round(score, 2) == 71.43


def test_weighted_overall_without_buckets_is_none():
    assert _weighted_overall({}, {"performance": 0.4}) is None
