"""CLI for soap-rest-mapping-verifier."""

from __future__ import annotations

import argparse
import sys

from soap_rest_mapping_verifier.engine import audit_pairs, generate_pairs


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="soap-rest-verify")
    sub = p.add_subparsers(dest="cmd", required=True)
    ap = sub.add_parser("audit")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--total", type=int, default=400)
    ap.add_argument("--allow-faults", action="store_true")
    args = p.parse_args(argv)
    try:
        res = audit_pairs(generate_pairs(seed=args.seed, total=args.total))
        print(
            f"SOAP-REST Audit: {res['exact_matches']}/{res['true_losses']} silent losses caught "
            f"({res['silent_loss_pct']}% loss rate, {res['false_positives']} FP)"
        )
        return 0 if (args.allow_faults or res["exact_matches"] == 0) else 2
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
