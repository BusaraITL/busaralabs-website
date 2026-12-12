#!/usr/bin/env bash
# Run from candidate in a disposable clean checkout. Supply a NEW absolute directory outside the repository.
set -euxo pipefail
export PYTHONDONTWRITEBYTECODE=1
export PYTHONUTF8=1
python -V
git --version
chromium --version
git rev-parse HEAD
python -m unittest -v test_release
python check_build.py "$1"
# Local diagnostic only. Production trust inputs must originate outside the build.
python browser.py "$1" "$(od -An -v -tx1 "$1/demo.pub" | tr -d ' \n')" "$(git rev-parse HEAD)" "$(sha256sum "$1/manifest.json" | cut -d' ' -f1)"
git diff --exit-code
