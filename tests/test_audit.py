#!/usr/bin/env python3
"""Schema and audit-boundary tests for the release package."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from release_contract import MANIFESTED_FILES, RELEASE_OBJECT_ID, REQUIRED_FILES
import verify_counterexample as vc


class AuditContractTests(unittest.TestCase):
    def test_stable_receipt_has_no_runtime_metadata(self) -> None:
        receipt = vc.verify()
        self.assertEqual(receipt["releaseObjectId"], RELEASE_OBJECT_ID)
        self.assertNotIn("runtime", receipt)
        self.assertEqual(receipt["negativeControlsRejected"], 6)

    def test_matrix_certificate_is_primitive(self) -> None:
        matrix = vc.verify()["matrixCertificate"]
        self.assertEqual(matrix["basis1"], ["e_x=(00->10)", "e_y=(00->01)"])
        self.assertEqual(matrix["d1"], [[-1, -1]])
        self.assertTrue(all(column == [0, 0] for column in matrix["sourceD2Columns"]))
        self.assertIn([1, -1], matrix["targetD2Columns"])
        self.assertIn([-1, 1], matrix["targetD2Columns"])
        self.assertEqual(len(matrix["sourceD2Basis"]), 4)
        self.assertEqual(len(matrix["targetD2Basis"]), 8)
        identity_index = matrix["targetD2Basis"].index("[00,01,10,11]")
        self.assertEqual(matrix["targetD2Columns"][identity_index], [1, -1])

    def test_claim_registry_is_bound_to_same_object(self) -> None:
        claims = json.loads((ROOT / "CLAIMS.json").read_text())
        self.assertEqual(claims["releaseObjectId"], RELEASE_OBJECT_ID)
        self.assertEqual(claims["claims"][-1]["status"], "unresolved-not-claimed")

    def test_two_layer_file_sets_are_disjoint_as_declared(self) -> None:
        self.assertEqual(
            REQUIRED_FILES - MANIFESTED_FILES,
            {
                "FAST_GATE_RECEIPT.json",
                "MANIFEST.sha256",
                "RELEASE_GATE_RECEIPT.json",
            },
        )

    def test_run_all_writes_only_to_build_directory(self) -> None:
        script = (ROOT / "run_all.sh").read_text()
        self.assertNotIn("--output REPLAY_RECEIPT.json", script)
        self.assertIn("--result-output \"$BUILD/python-result.json\"", script)
        self.assertIn("verify_package.py --release-ready", script)
        self.assertIn("PYTHONDONTWRITEBYTECODE=1", script)
        self.assertIn("source-before.sha256", script)

    def test_standalone_package_checks_disable_bytecode(self) -> None:
        plan = json.loads((ROOT / "GATE_PLAN.json").read_text())
        package_checks = [
            command["argv"]
            for command in plan["commands"]
            if "verify_package.py" in command["argv"]
        ]
        self.assertEqual(len(package_checks), 2)
        for argv in package_checks:
            self.assertEqual(argv[:3], ["python3", "-B", "verify_package.py"])


if __name__ == "__main__":
    unittest.main()
