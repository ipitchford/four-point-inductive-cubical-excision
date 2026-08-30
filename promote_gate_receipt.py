#!/usr/bin/env python3
"""Create the immutable second-layer release receipt from a passed fast gate."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from release_contract import MANIFESTED_FILES, RELEASE_OBJECT_ID, REQUIRED_FILES

ROOT = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", default=ROOT / "RELEASE_GATE_RECEIPT.json", type=Path)
    args = parser.parse_args()
    bundled_fast = ROOT / "FAST_GATE_RECEIPT.json"
    if args.input.resolve() != bundled_fast.resolve():
        bundled_fast.write_bytes(args.input.read_bytes())
    fast = json.loads(bundled_fast.read_text())
    if fast.get("status") != "passed" or not fast.get("completedAt"):
        raise SystemExit("fast-gate receipt is not complete and passed")
    manifest = ROOT / "MANIFEST.sha256"
    receipt = {
        "schemaVersion": "1.0",
        "status": "PASS",
        "releaseObjectId": RELEASE_OBJECT_ID,
        "manifestSha256": sha256(manifest),
        "manifestEntries": len(MANIFESTED_FILES),
        "requiredFileCount": len(REQUIRED_FILES),
        "gatePlan": fast.get("plan"),
        "gatePlanSha256": fast.get("planSha256"),
        "gateReceiptSha256": sha256(bundled_fast),
        "gitHeadAtGate": fast.get("gitHead"),
        "completedAt": fast["completedAt"],
        "assuranceBoundary": "producer-side deterministic release gate; not independent reproduction or peer review",
    }
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PROMOTED_RELEASE_GATE manifest_sha256={receipt['manifestSha256']}")


if __name__ == "__main__":
    main()
