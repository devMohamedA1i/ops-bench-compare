"""Statistical benchmark comparison (Welch's t-test, median deltas)."""

from __future__ import annotations

import math
import statistics


def describe(samples):
    values = [float(v) for v in samples or []]
    if not values:
        raise ValueError("at least one sample is required")
    return {
        "n": len(values),
        "mean": round(statistics.fmean(values), 6),
        "median": round(statistics.median(values), 6),
        "stdev": round(statistics.stdev(values), 6) if len(values) > 1 else 0.0,
        "min": min(values),
        "max": max(values),
    }


def welch_t(a, b):
    values_a = [float(v) for v in a or []]
    values_b = [float(v) for v in b or []]
    if len(values_a) < 2 or len(values_b) < 2:
        return {"t": 0.0, "df": 0.0}
    mean_a, mean_b = statistics.fmean(values_a), statistics.fmean(values_b)
    var_a = statistics.variance(values_a)
    var_b = statistics.variance(values_b)
    denom = math.sqrt(var_a / len(values_a) + var_b / len(values_b))
    if denom == 0:
        return {"t": 0.0, "df": float(len(values_a) + len(values_b) - 2)}
    t_stat = (mean_a - mean_b) / denom
    numerator = (var_a / len(values_a) + var_b / len(values_b)) ** 2
    denominator = 0.0
    if len(values_a) > 1:
        denominator += (var_a / len(values_a)) ** 2 / (len(values_a) - 1)
    if len(values_b) > 1:
        denominator += (var_b / len(values_b)) ** 2 / (len(values_b) - 1)
    df = numerator / denominator if denominator else float(len(values_a) + len(values_b) - 2)
    return {"t": round(t_stat, 6), "df": round(df, 4)}


def compare(baseline, candidate, tolerance_pct=5.0, higher_is_better=False):
    base = describe(baseline)
    cand = describe(candidate)
    if base["median"]:
        delta_pct = round(100 * (cand["median"] - base["median"]) / base["median"], 4)
    else:
        delta_pct = 0.0 if cand["median"] == 0 else 100.0
    worsened = delta_pct > tolerance_pct if not higher_is_better else delta_pct < -tolerance_pct
    improved = delta_pct < -tolerance_pct if not higher_is_better else delta_pct > tolerance_pct
    status = "regression" if worsened else "improvement" if improved else "unchanged"
    return {
        "baseline": base,
        "candidate": cand,
        "median_delta_pct": delta_pct,
        "mean_delta_pct": round(100 * (cand["mean"] - base["mean"]) / base["mean"], 4)
        if base["mean"]
        else 0.0,
        "welch": welch_t(baseline, candidate),
        "tolerance_pct": tolerance_pct,
        "higher_is_better": higher_is_better,
        "status": status,
        "regression": status == "regression",
    }


def load_samples(path):
    if str(path).endswith(".json"):
        import json

        with open(path, encoding="utf-8") as handle:
            data = json.loads(handle.read())
        if isinstance(data, dict):
            return data.get("samples") or data.get("values") or []
        return list(data)
    values = []
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped:
            values.append(float(stripped.split(",")[-1]))
    return values
