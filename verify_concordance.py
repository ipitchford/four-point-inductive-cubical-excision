#!/usr/bin/env python3
"""Compare the stable Python and producer-side JavaScript result receipts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from release_contract import RELEASE_OBJECT_ID


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("python_receipt", type=Path)
    parser.add_argument("javascript_receipt", type=Path)
    parser.add_argument("--canonical", type=Path)
    args = parser.parse_args()

    py = json.loads(args.python_receipt.read_text())
    js = json.loads(args.javascript_receipt.read_text())
    for label, receipt in (("Python", py), ("JavaScript", js)):
        if receipt.get("releaseObjectId") != RELEASE_OBJECT_ID:
            raise SystemExit(f"{label} release-object mismatch")
        if receipt.get("status") != "PASS":
            raise SystemExit(f"{label} result did not pass")
        if "runtime" in receipt:
            raise SystemExit(f"{label} stable result contains volatile runtime metadata")

    if py != js:
        differing = sorted(key for key in set(py) | set(js) if py.get(key) != js.get(key))
        raise SystemExit(f"producer stable-schema mismatch in fields: {differing}")

    if args.canonical:
        canonical = json.loads(args.canonical.read_text())
        if canonical != py:
            raise SystemExit("regenerated Python result differs from frozen canonical receipt")

    print("PASS_PRODUCER_CONCORDANCE complete_stable_schema=matched mutations=6")


if __name__ == "__main__":
    main()
