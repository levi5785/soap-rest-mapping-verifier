"""Collect reproducible metrics from test coverage and experiment artifacts."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = ROOT / "docs" / "experiments"
METRICS_OUT = ROOT / "docs" / "metrics.json"


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect metrics for docs/metrics.json")
    parser.add_argument("--skip-tests", action="store_true", help="Reuse existing coverage.json")
    args = parser.parse_args()

    if not args.skip_tests or not (ROOT / "coverage.json").exists():
        res = subprocess.run([sys.executable, "tools/run_tests.py"], cwd=ROOT)
        if res.returncode != 0:
            return res.returncode

    cov = json.loads((ROOT / "coverage.json").read_text("utf-8"))
    exp1 = json.loads((EXP_DIR / "exp1_loss_summary.json").read_text("utf-8"))
    exp2 = json.loads((EXP_DIR / "exp2_by_class.json").read_text("utf-8"))
    exp3 = json.loads((EXP_DIR / "exp3_floor.json").read_text("utf-8"))

    metrics = {
        "tests_total": cov["tests_total"],
        "tests_failed": cov["tests_failed"],
        "coverage_line_pct": cov["coverage_line_pct"],
        "total_payloads": exp1["total_payloads"],
        "true_losses": exp1["true_losses"],
        "silent_loss_pct": exp1["silent_loss_pct"],
        "exact_matches": exp1["exact_matches"],
        "false_positives": exp1["false_positives"],
        "resolution_floor_pct": exp3["resolution_floor_pct"],
        "precision_truncation": exp2["precision_truncation"],
        "cardinality_collapse": exp2["cardinality_collapse"],
        "timezone_strip": exp2["timezone_strip"],
        "null_empty_conflation": exp2["null_empty_conflation"],
    }

    payload = {
        "project": "soap-rest-mapping-verifier",
        "metrics": metrics,
        "receipts": [
            {"key": "total_payloads", "anchors": ["400 schema-valid", "400 pairs"]},
            {"key": "true_losses", "anchors": ["88 of 400", "88/88"]},
            {"key": "silent_loss_pct", "anchors": ["22.0%"]},
            {"key": "exact_matches", "anchors": ["88/88", "88 of 88"]},
            {"key": "false_positives", "anchors": ["0 false positives"]},
            {"key": "resolution_floor_pct", "anchors": ["0.321%"]},
            {"key": "precision_truncation", "anchors": ["28 payloads"]},
            {"key": "cardinality_collapse", "anchors": ["24 payloads"]},
            {"key": "timezone_strip", "anchors": ["20 payloads"]},
            {"key": "null_empty_conflation", "anchors": ["16 payloads"]},
            {"key": "tests_total", "anchors": [f"{cov['tests_total']} tests"]},
            {"key": "coverage_line_pct", "anchors": [f"{cov['coverage_line_pct']}%"]},
        ],
    }
    METRICS_OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"collect_metrics: wrote {len(metrics)} metrics and {len(payload['receipts'])} receipts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
