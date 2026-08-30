#!/usr/bin/env python3
"""Freeze the exact first-layer release manifest."""

from __future__ import annotations

import hashlib
from pathlib import Path

from release_contract import MANIFESTED_FILES

ROOT = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    missing = sorted(name for name in MANIFESTED_FILES if not (ROOT / name).is_file())
    if missing:
        raise SystemExit(f"cannot freeze manifest; missing files: {missing}")
    lines = [f"{sha256(ROOT / name)}  {name}" for name in sorted(MANIFESTED_FILES)]
    (ROOT / "MANIFEST.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"FROZE_MANIFEST entries={len(lines)} sha256={sha256(ROOT / 'MANIFEST.sha256')}")


if __name__ == "__main__":
    main()

