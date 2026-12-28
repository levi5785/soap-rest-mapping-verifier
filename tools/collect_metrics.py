"""Collect verified metrics for soap-rest-mapping-verifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--skip-tests", action="store_true")
    p.parse_args()
    cov = json.loads((ROOT / "coverage.json").read_text("utf-8"))
    exp1 = json.loads((ROOT / "docs/experiments/exp1_loss_summary.json").read_text("utf-8"))
    metrics = {
        "tests_total": cov["tests_total"],
        "coverage_line_pct": cov["coverage_line_pct"],
        "total_payloads": exp1["total_payloads"],
        "true_losses": exp1["true_losses"],
        "silent_loss_pct": exp1["silent_loss_pct"],
        "exact_matches": exp1["exact_matches"],
        "false_positives": exp1["false_positives"],
        "resolution_floor_pct": exp1["resolution_floor_pct"],
    }
    anchors = {
        "tests_total": ["{} tests"],
        "coverage_line_pct": ["{}% line coverage"],
        "total_payloads": ["{} payloads"],
        "true_losses": ["{} of 400"],
        "silent_loss_pct": ["{}% silent semantic loss"],
        "exact_matches": ["{} of 88 losses"],
        "false_positives": ["{} false positives"],
        "resolution_floor_pct": ["{}% resolution floor"],
    }
    docs = [
        "README.md", "CHANGELOG.md",
        "docs/adr/ADR-001-decimal-cardinality.md",
        "docs/adr/ADR-002-timezone-nil.md",
        "docs/adr/ADR-003-measurement-boundary.md",
    ]
    (ROOT / "docs/metrics.json").write_text(
        json.dumps(
            {"metrics": metrics, "anchors": anchors, "checked_documents": docs}, indent=2
        ) + "\n",
        "utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
