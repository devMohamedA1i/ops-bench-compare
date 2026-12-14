# ops-bench-compare

Statistical benchmark comparator (Welch's t-test / median delta) flagging regressions across refs.
A Python package for DevOps, observability, and release operations that runs locally, with a test suite designed to pass completely offline.

## Problem

Benchmark noise makes "slower?" unanswerable by eye. This comparator summarizes both sample sets, runs Welch's t-test, and flags median regressions beyond a tolerance.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compare two sample files:

```bash
ops-bench-compare baseline.json candidate.json --fail-on-regression
```

3. Throughput metrics (higher is better):

```bash
ops-bench-compare base.txt cand.txt --higher-is-better --tolerance-pct 3 --format json
```

## Architecture

Sample files accept JSON arrays/objects or one number per line. Comparison reports mean/median/stdev, median and mean deltas, and the Welch t statistic with Welch–Satterthwaite degrees of freedom. Status is `regression`, `improvement`, or `unchanged` relative to the tolerance band.

## Usage

```python
from ops_bench_compare import compare

print(compare([10, 11, 9], [20, 21, 19])["status"])
```

CLI flags: positional `baseline` and `candidate`, `--tolerance-pct`, `--higher-is-better`, `--format {text,json}`, and `--fail-on-regression`.

## License

Apache-2.0. See [LICENSE](LICENSE).
