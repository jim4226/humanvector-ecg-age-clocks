"""Mutation tests on in-memory copies of the public aggregate release."""

import contextlib
import io
import json
import math
from pathlib import Path
import tempfile
import unittest

import audit_ecg


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.raw, self.ledger, self.log = audit_ecg.read_release(audit_ecg.REVEAL)
        self.primary = self.raw["primary"]
        self.d4 = self.primary["D4"]
        self.record = self.ledger[self.primary["label"]]

    def check(self):
        return audit_ecg.audit(self.raw, self.ledger, self.log)

    def test_published_result(self):
        report = self.check()
        row = report["primary"]
        self.assertEqual(report["branch"], "null")
        self.assertEqual((report["eligible"], row["n"], row["events"]), (75063, 74715, 2583))
        self.assertAlmostEqual(row["p_lrt"], 0.4780006303201104)
        self.assertAlmostEqual(row["p_wald"], 0.4705383899412324)
        self.assertAlmostEqual(row["refit_delta_c"], 0.000078084553478, places=11)
        self.assertAlmostEqual(row["frozen_delta_c"], 0.000158792336030, places=11)
        self.assertEqual((report["oos"]["n"], report["oos"]["events"]), (39744, 2024))

    def test_boundary_and_secondary_branch_rules(self):
        self.assertFalse(audit_ecg.association(1, 0.01))
        self.assertFalse(audit_ecg.association(1.2, 0.05))
        self.assertTrue(audit_ecg.association(1.2, 0.049))
        for success, lower, expected in ((True, 0, "mixed"), (True, 0.001, "positive"),
                                         (False, 0.001, "null")):
            primary = {"success": success, "refit_delta_c_ci": [lower, 0.002]}
            self.assertEqual(audit_ecg.primary_branch(primary), expected)

    def test_robustness_cannot_decide_the_reveal(self):
        # Force a second-arm success to test routing, without editing any files.
        oos = self.raw["oos"]
        p = math.erfc(2)
        oos["D4"].update(LRT_chi2=8.0, LRT_p=p, success=True)
        self.ledger[oos["label"]]["D4_LRT_p"] = round(p, 4)
        report = self.check()
        self.assertTrue(report["oos"]["success"])
        self.assertEqual(report["branch"], "null")

    def test_rejects_forged_branch_even_if_all_three_copies_match(self):
        self.raw["branch"] = self.ledger["selected_branch"] = self.log["branch"] = "positive"
        with self.assertRaisesRegex(ValueError, "primary-only"):
            self.check()

    def test_rejects_edited_lrt_even_if_ledger_agrees(self):
        self.d4["LRT_p"] = self.d4["p_wald"]
        self.record["D4_LRT_p"] = round(self.d4["p_wald"], 4)
        with self.assertRaisesRegex(ValueError, "LRT_p"):
            self.check()

    def test_rejects_wrong_wald_or_interval(self):
        self.d4["p_wald"] = 0.99
        with self.assertRaisesRegex(ValueError, "p_wald"):
            self.check()
        self.d4["CI"][0] -= 0.01
        with self.assertRaisesRegex(ValueError, "midpoint"):
            self.check()

    def test_rejects_nonfinite_or_wrong_types(self):
        for bad in (math.nan, math.inf, False, None, "0.5", -1):
            self.d4["LRT_chi2"] = bad
            with self.subTest(value=bad), self.assertRaisesRegex(ValueError, "LRT_chi2"):
                self.check()

    def test_rejects_interchanged_refitted_and_frozen_changes(self):
        frozen = self.raw["prediction"][self.primary["label"]]
        frozen["delta_C_frozen"] = self.primary["delta_C"]
        with self.assertRaisesRegex(ValueError, "delta_C_frozen"):
            self.check()

    def test_rejects_inconsistent_denominators(self):
        self.log["fitted_complete_case_N"] = self.log["eligible_pool_N"]
        with self.assertRaisesRegex(ValueError, "complete cases"):
            self.check()

    def test_rejects_missing_model_and_false_flag(self):
        self.d4["success"] = 0
        with self.assertRaisesRegex(ValueError, "success"):
            self.check()
        self.primary["failed_models"] = [{"model": "M2"}]
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.check()

    def test_cli_emits_parsable_json(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(audit_ecg.main(["--json"]), 0)
        self.assertEqual(json.loads(output.getvalue()), self.check())

    def test_cli_reports_missing_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            for text in (None, '{"branch": "null", "branch": "positive"}'):
                if text is not None:
                    (Path(directory) / audit_ecg.FILES[0]).write_text(text, encoding="utf-8")
                error = io.StringIO()
                with contextlib.redirect_stderr(error):
                    self.assertEqual(audit_ecg.main(["--reveal", directory]), 1)
                self.assertIn("[FAIL]", error.getvalue())
                if text is not None:
                    self.assertIn("duplicate field", error.getvalue())


if __name__ == "__main__":
    unittest.main()
