#!/usr/bin/env bash
# Run from clean candidate directory. Supply a NEW absolute output, axe and G2-003 B2 artifact.zip.
set -euxo pipefail
export PYTHONDONTWRITEBYTECODE=1
mkdir "$1"
git rev-parse HEAD
python -V
git --version
chromium --version
python -m unittest -v test_release
for v in B1 B2; do
  d="$1/$v"
  python check_build.py "$d" "$v"
  python browser.py "$d" "$(od -An -v -tx1 "$d/demo.pub" | tr -d ' \n')" "$(git rev-parse HEAD)" "$(sha256sum "$d/manifest.json"|cut -d' ' -f1)" > "$1/$v.log"
done
echo "880970c081707360e64f34cea25ff91892f5bc95675b0776925b9709dd8a68bb  $2" | sha256sum -c -
python art_review.py "$1"
python hero_test.py "$1" > "$1/hero.log"
python corporate_test.py "$1" "$2" > "$1/corporate.log"
python contrast.py "$1"
python measure.py "$1" "$3" > "$1/performance.jsonl"
python record_motion.py "$1"
git diff --exit-code
