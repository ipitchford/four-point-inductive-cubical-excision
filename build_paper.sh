#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: bash build_paper.sh BUILD_DIR" >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
GEN="$OUT/generated"
TEX_OUT="$OUT/tex"
mkdir -p "$GEN" "$TEX_OUT"

export SOURCE_DATE_EPOCH=1788069600
export FORCE_SOURCE_DATE=1
export TZ=UTC

latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$TEX_OUT" "$ROOT/paper.tex"
cp "$TEX_OUT/paper.pdf" "$GEN/four-point-inductive-cubical-excision-paper.pdf"

echo "PASS_PDF_BUILD output=$GEN/four-point-inductive-cubical-excision-paper.pdf"
