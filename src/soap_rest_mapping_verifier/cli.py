"""CLI for soap-rest-mapping-verifier with diagnostic table, JSON output, and strict exit codes."""

from __future__ import annotations

import argparse
import json
import sys

from soap_rest_mapping_verifier.engine import audit_pairs, generate_pairs


def _format_table(res: dict) -> str:
    header = (
        f"SOAP-to-REST Semantic Fidelity Audit "
        f"(Payloads: {res['total_payloads']} | Silent Losses: {res['true_losses']} | "
        f"Rate: {res['silent_loss_pct']:.1f}%)"
    )
    sep = "-" * 74
    cols = (
        f"{'Semantic Loss Class':<30} {'Sheet Flagged':>14} "
        f"{'Verifier Caught':>16} {'Status':>10}"
    )
    classes = [
        ("precision_truncation", res["by_class"].get("precision_truncation", 0)),
        ("cardinality_collapse", res["by_class"].get("cardinality_collapse", 0)),
        ("timezone_strip", res["by_class"].get("timezone_strip", 0)),
        ("null_empty_conflation", res["by_class"].get("null_empty_conflation", 0)),
    ]
    lines = [header, sep, cols, sep]
    for cls_name, cnt in classes:
        status = "LOSS" if cnt > 0 else "CLEAN"
        lines.append(f"{cls_name:<30} {'0':>14} {cnt:>16} {status:>10}")
    lines.append(sep)
    lines.append(
        f"Summary: Caught {res['exact_matches']}/{res['true_losses']} silent losses "
        f"({res['false_positives']} FP | resolution floor {res['resolution_floor_pct']}%)."
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="soap-rest-verify",
        description="Verify SOAP/XML to REST/JSON semantic fidelity beyond schema validation.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    ap = sub.add_parser("audit", help="Run semantic fidelity audit on seeded XML/JSON pairs.")
    ap.add_argument("--seed", type=int, default=42, help="Deterministic payload seed.")
    ap.add_argument("--total", type=int, default=400, help="Total payload pairs (>=100).")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    ap.add_argument(
        "--allow-faults",
        action="store_true",
        help="Return exit code 0 even when silent semantic losses are detected.",
    )
    args = parser.parse_args(argv)

    try:
        res = audit_pairs(generate_pairs(seed=args.seed, total=args.total))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    summary = {k: v for k, v in res.items() if k != "rows"}
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(_format_table(summary))
    return 0 if (args.allow_faults or res["exact_matches"] == 0) else 2


if __name__ == "__main__":
    raise SystemExit(main())
