from api.routes import route


def test_tcs_001_prefix_returns_matches():
    assert route("/suggest", "a") == ["ab", "ac"]


def test_tcs_002_empty_prefix_returns_nothing():
    assert route("/suggest", "") == []
