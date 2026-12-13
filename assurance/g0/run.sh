#!/bin/bash
# From an isolated checkout with this directory available as the first argument.
set -eu
set -x
git --version
node -v
npm -v
python -V
python -c 'import importlib.metadata as m; print(m.version("playwright"))'
npm ci --cache /tmp/busara-npm --ignore-scripts --no-audit --no-fund --fetch-retries=0
npm run build
temp=$(mktemp -d)
cp -r src build.js "$temp/"
sed -i '1s/^v//' "$temp/src/js/modules/ui.js"
NODE_PATH="$PWD/node_modules" node "$temp/build.js"
test ! -e assets/js/diagnostic.js
cp "$temp/assets/js/main.bundle.js" assets/js/diagnostic.js
python "$1/probe.py"
python "$1/boundary.py"
git diff --exit-code
