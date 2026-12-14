import json

from ops_bench_compare import compare, welch_t
from ops_bench_compare.cli import main


def test_regression_detected():
    report = compare([10, 11, 9, 10, 10], [20, 21, 19, 20, 20], tolerance_pct=5.0)
    assert report["status"] == "regression"
    assert report["regression"] is True
    assert report["median_delta_pct"] == 100.0


def test_improvement_and_higher_is_better():
    report = compare([10, 9, 11], [5, 5, 6])
    assert report["status"] == "improvement"
    throughput = compare([100, 110, 90], [50, 55, 45], higher_is_better=True)
    assert throughput["status"] == "regression"


def test_welch():
    result = welch_t([1, 2, 3, 4], [10, 11, 12, 13])
    assert result["t"] < 0
    assert result["df"] > 0


def test_cli(tmp_path, capsys):
    base = tmp_path / "base.json"
    cand = tmp_path / "cand.json"
    base.write_text(json.dumps([10, 10, 10]))
    cand.write_text(json.dumps([20, 20, 20]))
    assert main([str(base), str(cand), "--format", "json", "--fail-on-regression"]) == 1
    assert '"regression": true' in capsys.readouterr().out
