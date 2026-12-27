#!/bin/bash
# Put the patch series on a clean checkout. Does nothing when it is already there.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); src=${1:?usage: apply.sh SRC}; version=$(cat "$here/CHROMIUM_VERSION")
cd "$src"
. chrome/VERSION
[ "$MAJOR.$MINOR.$BUILD.$PATCH" = "$version" ] || { echo "checkout is not $version" >&2; exit 1; }
stamp=$(cat "$here"/patches/series/*.patch | sha256sum | cut -d' ' -f1)
if [ "$(cat .git/zchromium-series 2>/dev/null || true)" = "$stamp" ]; then echo "patches already applied"; exit 0; fi
git diff --quiet HEAD -- || { echo "the checkout has changes; clean it first" >&2; exit 1; }
for p in "$here"/patches/series/*.patch; do echo "apply $(basename "$p")"; git apply --index "$p"; done
git reset -q
echo "$stamp" > .git/zchromium-series
