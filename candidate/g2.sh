#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
mkdir "$1"
python -m unittest -v test_release
for v in A B C; do
  d="$1/$v"
  python check_build.py "$d" "$v"
  python browser.py "$d" "$(od -An -v -tx1 "$d/demo.pub" | tr -d ' \n')" "$(git rev-parse HEAD)" "$(sha256sum "$d/manifest.json"|cut -d' ' -f1)" > "$1/$v.log"
done
python art_review.py "$1" > "$1/observations.jsonl"
git diff --exit-code
