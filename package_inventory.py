#!/usr/bin/env python3
"""Emit a complete path-and-hash inventory for a replay source tree."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=Path(__file__).resolve().parent, type=Path)
    parser.add_argument("--exclude", action="append", default=[], type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    excluded = [path.resolve() for path in args.exclude]

    for path in sorted(candidate for candidate in root.rglob("*") if candidate.is_file()):
        resolved = path.resolve()
        relative = path.relative_to(root)
        if relative.parts[0] == ".git":
            continue
        if any(resolved == item or item in resolved.parents for item in excluded):
            continue
        print(f"{sha256(path)}  {relative.as_posix()}")


if __name__ == "__main__":
    main()
