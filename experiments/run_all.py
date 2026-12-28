"""3 deterministic experiments for soap-rest-mapping-verifier."""

from __future__ import annotations

import json
from pathlib import Path

from soap_rest_mapping_verifier.engine import audit_pairs, generate_pairs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/experiments"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    res = audit_pairs(generate_pairs(seed=42, total=400))
    (OUT / "exp1_loss_summary.json").write_text(
        json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=2) + "\n", "utf-8"
    )
    (OUT / "exp2_by_class.json").write_text(json.dumps(res["by_class"], indent=2) + "\n", "utf-8")
    (OUT / "exp3_floor.json").write_text(
        json.dumps({"resolution_floor_pct": res["resolution_floor_pct"]}, indent=2) + "\n", "utf-8"
    )
    (OUT / "exp_explorer_rows.json").write_text(
        json.dumps(res["rows"][:80], indent=2) + "\n", "utf-8"
    )
    labels = [
        "precision_truncation",
        "cardinality_collapse",
        "timezone_strip",
        "null_empty_conflation",
    ]
    (OUT / "exp_chart_data.json").write_text(
        json.dumps({
            "title": "Silent Semantic Losses Inside 100%-Mapped SOAP-to-REST Payloads",
            "labels": [x.replace("_", "\n") for x in labels],
            "series_a_name": "Mapping Sheet Flagged",
            "series_a": [0, 0, 0, 0],
            "series_b_name": "Semantic Verifier Caught",
            "series_b": [res["by_class"].get(k, 0) for k in labels],
            "ylabel": "Payloads (count)",
        }, indent=2) + "\n",
        "utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
