"""Strict phrase-anchored receipt verifier for README.md against docs/metrics.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    metrics_path = ROOT / "docs" / "metrics.json"
    readme_path = ROOT / "README.md"
    exp1_path = ROOT / "docs" / "experiments" / "exp1_loss_summary.json"
    exp2_path = ROOT / "docs" / "experiments" / "exp2_by_class.json"
    exp3_path = ROOT / "docs" / "experiments" / "exp3_floor.json"

    data = json.loads(metrics_path.read_text("utf-8"))
    readme = readme_path.read_text("utf-8")
    exp1 = json.loads(exp1_path.read_text("utf-8"))
    exp2 = json.loads(exp2_path.read_text("utf-8"))
    exp3 = json.loads(exp3_path.read_text("utf-8"))

    metrics = data["metrics"]
    receipts = data["receipts"]
    errors: list[str] = []

    for key in (
        "total_payloads",
        "true_losses",
        "silent_loss_pct",
        "exact_matches",
        "false_positives",
    ):
        if metrics.get(key) != exp1.get(key):
            errors.append(f"Drift between metrics.json and exp1 for {key}")

    for cls_key in (
        "precision_truncation",
        "cardinality_collapse",
        "timezone_strip",
        "null_empty_conflation",
    ):
        if metrics.get(cls_key) != exp2.get(cls_key):
            errors.append(f"Drift between metrics.json and exp2 for {cls_key}")

    if metrics.get("resolution_floor_pct") != exp3.get("resolution_floor_pct"):
        errors.append("Drift between metrics.json and exp3 for resolution_floor_pct")

    for item in receipts:
        key = item["key"]
        patterns = item["anchors"]
        if not isinstance(patterns, list) or not patterns:
            errors.append(f"Receipt '{key}' anchors must be a non-empty list of phrases")
            continue
        if not any(phrase in readme for phrase in patterns):
            errors.append(
                f"Receipt '{key}' (value={metrics.get(key)}) missing from README.md; "
                f"expected one of {patterns}"
            )

    if errors:
        for err in errors:
            print(f"RECEIPT FAIL: {err}", file=sys.stderr)
        return 1

    n = len(receipts)
    print(f"check_numbers: PASS ({n}/{n} phrase-anchored receipts verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
