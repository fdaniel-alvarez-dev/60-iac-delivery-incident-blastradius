from __future__ import annotations

import argparse
from pathlib import Path

from .core import generate_report, run_validation


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="portfolio_proof",
        description="Deterministic ML infra + delivery + reliability guardrails demo.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    pr = sub.add_parser("report", help="Generate artifacts/report.md (plus JSON evidence).")
    pr.add_argument("--inputs", default="examples", help="Inputs directory (default: examples).")
    pr.add_argument("--out", default="artifacts/report.md", help="Output markdown path.")

    pv = sub.add_parser("validate", help="Validate baseline inputs; non-zero on violations.")
    pv.add_argument("--inputs", default="examples", help="Inputs directory (default: examples).")
    pv.add_argument(
        "--scope",
        default="baseline",
        choices=("baseline", "all"),
        help="Validate only baseline (default) or all inputs including scenarios.",
    )
    pv.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as failures.",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    inputs_dir = Path(args.inputs)
    if args.cmd == "report":
        out_path = Path(args.out)
        generate_report(inputs_dir=inputs_dir, out_report_md=out_path)
        return 0

    if args.cmd == "validate":
        return run_validation(inputs_dir=inputs_dir, scope=args.scope, strict=args.strict)

    raise AssertionError(f"Unhandled cmd: {args.cmd}")

