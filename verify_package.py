#!/usr/bin/env python3
"""Fail-closed checks for the immutable two-layer release package."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from release_contract import (
    MANIFESTED_FILES,
    PDF_NAME,
    RELEASE_OBJECT_ID,
    REQUIRED_FILES,
    VERSION,
)

ROOT = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_manifest(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in path.read_text().splitlines():
        expected, relative = line.split("  ", 1)
        if relative in entries:
            raise SystemExit(f"duplicate manifest path: {relative}")
        entries[relative] = expected
    return entries


def payload_files() -> set[str]:
    """Return the distributable checkout inventory, excluding local work areas."""
    files: set[str] = set()
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if relative.parts[0] in {".git", "build"}:
            continue
        files.add(relative.as_posix())
    return files


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--release-ready",
        action="store_true",
        help="require and validate the terminal second-layer gate receipt",
    )
    args = parser.parse_args()

    missing = sorted(name for name in REQUIRED_FILES if not (ROOT / name).is_file())
    if missing:
        raise SystemExit(f"missing required files: {missing}")
    actual_files = payload_files()
    if actual_files != set(REQUIRED_FILES):
        missing_payload = sorted(set(REQUIRED_FILES) - actual_files)
        undeclared_payload = sorted(actual_files - set(REQUIRED_FILES))
        raise SystemExit(
            "release payload file-set mismatch; "
            f"missing={missing_payload} undeclared={undeclared_payload}"
        )

    receipt = json.loads((ROOT / "REPLAY_RECEIPT.json").read_text())
    if receipt.get("releaseObjectId") != RELEASE_OBJECT_ID or receipt.get("status") != "PASS":
        raise SystemExit("canonical replay receipt is not bound to the passing release object")
    if "runtime" in receipt:
        raise SystemExit("canonical replay receipt contains volatile runtime metadata")
    if receipt["relativeHomology"]["H1(B,L)"].split(",")[0] != "Z":
        raise SystemExit("source relative homology is not Z")
    if receipt["relativeHomology"]["H1(X,A)"] != "0":
        raise SystemExit("target relative homology is not zero")
    if receipt["negativeControlsRejected"] != 6:
        raise SystemExit("canonical receipt does not record all six semantic controls")
    matrix = receipt["matrixCertificate"]
    if matrix["basis1"] != ["e_x=(00->10)", "e_y=(00->01)"]:
        raise SystemExit("matrix certificate uses an unexpected relative one-basis")
    if matrix["d1"] != [[-1, -1]] or any(
        any(entry != 0 for entry in column) for column in matrix["sourceD2Columns"]
    ):
        raise SystemExit("source matrix certificate is incorrect")
    if matrix["targetD2ImageGenerator"] != [1, -1]:
        raise SystemExit("target matrix image generator is incorrect")
    if len(matrix.get("sourceD2Basis", [])) != 4 or len(matrix.get("targetD2Basis", [])) != 8:
        raise SystemExit("matrix certificate does not label every degree-two basis column")
    identity_index = matrix["targetD2Basis"].index("[00,01,10,11]")
    if matrix["targetD2Columns"][identity_index] != [1, -1]:
        raise SystemExit("identity-square label is not bound to its target matrix column")

    claims = json.loads((ROOT / "CLAIMS.json").read_text())
    if claims.get("releaseObjectId") != RELEASE_OBJECT_ID:
        raise SystemExit("claims registry release-object mismatch")
    if [claim["id"] for claim in claims["claims"]] != ["C1", "C2", "C3", "C4", "C5"]:
        raise SystemExit("claims registry identifiers changed")
    if claims["claims"][-1]["status"] != "unresolved-not-claimed":
        raise SystemExit("historical novelty is not kept unresolved")

    manifest_path = ROOT / "MANIFEST.sha256"
    entries = parse_manifest(manifest_path)
    if set(entries) != set(MANIFESTED_FILES):
        missing_entries = sorted(set(MANIFESTED_FILES) - set(entries))
        extra_entries = sorted(set(entries) - set(MANIFESTED_FILES))
        raise SystemExit(f"manifest file-set mismatch; missing={missing_entries} extra={extra_entries}")
    for relative, expected in entries.items():
        actual = sha256(ROOT / relative)
        if actual != expected:
            raise SystemExit(f"manifest mismatch: {relative}")

    pdf = ROOT / PDF_NAME
    if not pdf.read_bytes().startswith(b"%PDF-") or pdf.stat().st_size < 100_000:
        raise SystemExit("canonical PDF failed structural checks")

    cff = (ROOT / "CITATION.cff").read_text()
    if f"version: {VERSION}" not in cff:
        raise SystemExit("CITATION.cff version mismatch")

    if args.release_ready:
        gate = json.loads((ROOT / "RELEASE_GATE_RECEIPT.json").read_text())
        fast_path = ROOT / "FAST_GATE_RECEIPT.json"
        fast = json.loads(fast_path.read_text())
        plan_path = ROOT / "GATE_PLAN.json"
        plan = json.loads(plan_path.read_text())
        if gate.get("status") != "PASS" or gate.get("releaseObjectId") != RELEASE_OBJECT_ID:
            raise SystemExit("terminal release gate is not a pass for this release object")
        if gate.get("manifestSha256") != sha256(manifest_path):
            raise SystemExit("terminal release gate is bound to a different manifest")
        if gate.get("manifestEntries") != len(MANIFESTED_FILES):
            raise SystemExit("terminal release gate manifest count mismatch")
        if gate.get("requiredFileCount") != len(REQUIRED_FILES):
            raise SystemExit("terminal release gate required-file count mismatch")
        if fast.get("status") != "passed" or not fast.get("completedAt"):
            raise SystemExit("bundled fast-gate receipt is not complete and passed")
        if gate.get("gateReceiptSha256") != sha256(fast_path):
            raise SystemExit("terminal release gate does not hash the bundled fast-gate receipt")
        if gate.get("gatePlanSha256") != sha256(plan_path):
            raise SystemExit("terminal release gate does not hash the bundled gate plan")
        if fast.get("planSha256") != gate.get("gatePlanSha256"):
            raise SystemExit("fast-gate receipt and terminal receipt disagree on gate plan")
        if fast.get("plan") != plan.get("name") or gate.get("gatePlan") != plan.get("name"):
            raise SystemExit("gate receipt plan name mismatch")
        if fast.get("gitHead") != gate.get("gitHeadAtGate"):
            raise SystemExit("terminal release gate commit binding mismatch")
        if gate.get("completedAt") != fast.get("completedAt"):
            raise SystemExit("terminal release gate completion time mismatch")
        expected_ids = [command["id"] for command in plan["commands"]]
        passed_ids = [
            command.get("id")
            for command in fast.get("commands", [])
            if command.get("status") == "passed"
        ]
        if passed_ids != expected_ids:
            raise SystemExit("bundled fast-gate receipt does not pass the declared command sequence")

    print(
        f"PASS_PACKAGE required={len(REQUIRED_FILES)} manifested={len(MANIFESTED_FILES)} "
        f"release_object={RELEASE_OBJECT_ID} manifest_sha256={sha256(manifest_path)} "
        f"pdf_sha256={sha256(pdf)}"
    )


if __name__ == "__main__":
    main()
