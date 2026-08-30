#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMP_CREATED=0
if [[ ${1:-} == "--build-dir" && -n ${2:-} ]]; then
  BUILD="$(mkdir -p "$2" && cd "$2" && pwd)"
elif [[ $# -eq 0 ]]; then
  BUILD="$(mktemp -d "${TMPDIR:-/tmp}/four-point-cubical-replay.XXXXXX")"
  TEMP_CREATED=1
else
  echo "usage: bash run_all.sh [--build-dir PATH]" >&2
  exit 2
fi

cleanup() {
  if [[ $TEMP_CREATED -eq 1 ]]; then
    rm -rf "$BUILD"
  fi
}
trap cleanup EXIT

cd "$ROOT"
python3 verify_package.py --release-ready
python3 package_inventory.py --root "$ROOT" --exclude "$BUILD" > "$BUILD/source-before.sha256"
python3 verify_counterexample.py \
  --result-output "$BUILD/python-result.json" \
  --runtime-output "$BUILD/python-runtime.json" \
  > "$BUILD/python-stdout.json"
python3 -O verify_counterexample.py \
  --result-output "$BUILD/python-optimized-result.json" \
  --runtime-output "$BUILD/python-optimized-runtime.json" \
  > "$BUILD/python-optimized-stdout.json"
node verify_counterexample.mjs --runtime-output "$BUILD/javascript-runtime.json" \
  > "$BUILD/javascript-result.json"
python3 verify_concordance.py \
  "$BUILD/python-result.json" "$BUILD/javascript-result.json" \
  --canonical REPLAY_RECEIPT.json
cmp "$BUILD/python-result.json" "$BUILD/python-optimized-result.json"
python3 -m unittest discover -s tests -v
bash build_paper.sh "$BUILD"
python3 verify_generated.py --build-dir "$BUILD"
python3 verify_package.py --release-ready
python3 package_inventory.py --root "$ROOT" --exclude "$BUILD" > "$BUILD/source-after.sha256"
cmp "$BUILD/source-before.sha256" "$BUILD/source-after.sha256"

if [[ ${EP_REQUIRE_CLEAN_TREE:-0} == "1" ]] && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git diff --exit-code -- .
  test -z "$(git status --porcelain --untracked-files=all)"
fi

echo "PASS_ALL build_dir=$BUILD frozen_tree=unchanged"
