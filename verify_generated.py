#!/usr/bin/env python3
"""Validate disposable replay outputs without changing frozen release bytes."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from release_contract import PDF_NAME, RELEASE_OBJECT_ID

ROOT = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-dir", required=True, type=Path)
    args = parser.parse_args()
    build = args.build_dir.resolve()

    stable = json.loads((build / "python-result.json").read_text())
    if stable.get("releaseObjectId") != RELEASE_OBJECT_ID or stable.get("status") != "PASS":
        raise SystemExit("generated stable result is not the declared passing release object")
    for runtime_name in ("python-runtime.json", "python-optimized-runtime.json", "javascript-runtime.json"):
        runtime = json.loads((build / runtime_name).read_text())
        if runtime.get("releaseObjectId") != RELEASE_OBJECT_ID:
            raise SystemExit(f"runtime receipt is not bound to the release object: {runtime_name}")

    generated_pdf = build / "generated" / PDF_NAME
    if not generated_pdf.read_bytes().startswith(b"%PDF-") or generated_pdf.stat().st_size < 100_000:
        raise SystemExit("generated PDF failed structural checks")

    if shutil.which("pdftotext"):
        text = subprocess.run(
            ["pdftotext", str(generated_pdf), "-"],
            check=True,
            text=True,
            capture_output=True,
        ).stdout.lower()
        for phrase in ("four-point failure", "integral coefficients", "h1(b,l)"):
            compact_phrase = phrase.replace(" ", "")
            if phrase not in text and compact_phrase not in text.replace(" ", ""):
                raise SystemExit(f"generated PDF is missing semantic marker: {phrase}")

    canonical_pdf = ROOT / PDF_NAME
    byte_mode = os.environ.get("EP_REQUIRE_BYTE_IDENTICAL_PDF") == "1"
    if byte_mode and sha256(generated_pdf) != sha256(canonical_pdf):
        raise SystemExit("pinned-toolchain PDF bytes differ from the frozen canonical PDF")

    mode = "byte-identical" if byte_mode else "semantic-compile"
    print(f"PASS_GENERATED_OUTPUTS pdf_mode={mode} generated_pdf_sha256={sha256(generated_pdf)}")


if __name__ == "__main__":
    main()

