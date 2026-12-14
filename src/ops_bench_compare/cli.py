"""CLI for ops-bench-compare."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import compare, load_samples


def build_parser():
    p = argparse.ArgumentParser(prog="ops-bench-compare", description="Compare benchmark samples.")
    p.add_argument(
        "baseline", type=Path, help="baseline samples (JSON list/object or one number per line)"
    )
    p.add_argument("candidate", type=Path, help="candidate samples")
    p.add_argument("--tolerance-pct", type=float, default=5.0)
    p.add_argument("--higher-is-better", action="store_true")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-regression", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = compare(
            load_samples(args.baseline),
            load_samples(args.candidate),
            tolerance_pct=args.tolerance_pct,
            higher_is_better=args.higher_is_better,
        )
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            print(
                f"median {report['baseline']['median']} -> {report['candidate']['median']} "
                f"({report['median_delta_pct']:+.2f}%) status={report['status']} "
                f"t={report['welch']['t']}"
            )
        return 1 if args.fail_on_regression and report["regression"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
