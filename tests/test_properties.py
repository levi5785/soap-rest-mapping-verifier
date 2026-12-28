"""Property, CLI exit-code, and semantic-fidelity tests for soap-rest-mapping-verifier."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from soap_rest_mapping_verifier.cli import main as cli_main
from soap_rest_mapping_verifier.engine import audit_pairs, generate_pairs, verify_pair

PAIRS = generate_pairs(seed=42, total=400)


class TestSoapRest(unittest.TestCase):
    def test_all_88_semantic_losses_are_detected_with_zero_fp(self) -> None:
        res = audit_pairs(PAIRS)
        self.assertEqual(res["total_payloads"], 400)
        self.assertEqual(res["true_losses"], 88)
        self.assertEqual(res["silent_loss_pct"], 22.0)
        self.assertEqual(res["exact_matches"], 88)
        self.assertEqual(res["false_positives"], 0)
        self.assertEqual(res["resolution_floor_pct"], 0.321)

    def test_generator_is_deterministic_and_validates_minimum_size(self) -> None:
        self.assertEqual(generate_pairs(42, 120), generate_pairs(42, 120))
        with self.assertRaises(ValueError):
            generate_pairs(42, 10)

    def test_explicit_json_null_matches_xsi_nil_without_false_positive(self) -> None:
        pair = {
            "xml": (
                '<Pay><Fx>1.0000</Fx><Ts>2026-06-15T12:00:00Z</Ts>'
                '<Note nil="true"></Note><Fee>5.00</Fee></Pay>'
            ),
            "json": {"fx": "1.0000", "ts": "2026-06-15T12:00:00Z", "note": None, "fees": ["5.00"]},
        }
        self.assertEqual(verify_pair(pair), "clean")

    def test_cli_exit_codes_json_and_errors(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli_main(["audit"]), 2)
            self.assertEqual(cli_main(["audit", "--allow-faults"]), 0)
        self.assertIn("precision_truncation", out.getvalue())

        out_json = io.StringIO()
        with redirect_stdout(out_json):
            self.assertEqual(cli_main(["audit", "--json", "--allow-faults"]), 0)
        parsed = json.loads(out_json.getvalue())
        self.assertEqual(parsed["exact_matches"], 88)

        with redirect_stderr(err):
            self.assertEqual(cli_main(["audit", "--total", "10"]), 1)


def _mk(idx: int):
    def _t(self: unittest.TestCase) -> None:
        self.assertEqual(verify_pair(PAIRS[idx]), PAIRS[idx]["gt"])

    return _t


for _i in range(68):
    setattr(TestSoapRest, f"test_pair_{_i:03d}_semantic_fidelity", _mk(_i))


if __name__ == "__main__":
    unittest.main()
