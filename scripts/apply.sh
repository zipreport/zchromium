#!/bin/bash
# Put the patch series on a clean checkout. Does nothing when it is already there.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); src=${1:?usage: apply.sh SRC}; version=$(cat "$here/CHROMIUM_VERSION")
cd "$src"
. chrome/VERSION
[ "$MAJOR.$MINOR.$BUILD.$PATCH" = "$version" ] || { echo "checkout is not $version" >&2; exit 1; }
mark=.zchromium-series # not in .git: the build on GitHub leaves that out
stamp=$(cat "$here"/patches/series/*.patch "$here"/patches/skia/*.patch | sha256sum | cut -d' ' -f1)
if [ "$(cat $mark 2>/dev/null || true)" = "$stamp" ]; then echo "patches already applied"; exit 0; fi
skia=third_party/skia # a repository of its own inside the checkout
git diff --quiet HEAD -- && git -C $skia diff --quiet HEAD -- || { echo "the checkout has changes; clean it first" >&2; exit 1; }
for p in "$here"/patches/skia/*.patch; do git -C $skia apply --check "$p"; done
for p in "$here"/patches/series/*.patch; do echo "apply $(basename "$p")"; git apply --index "$p"; done
for p in "$here"/patches/skia/*.patch; do echo "apply skia/$(basename "$p")"; git -C $skia apply "$p"; done
git reset -q
echo "$stamp" > $mark
