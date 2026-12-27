#!/bin/bash
# Pack what headless_shell needs at run time, with a SHA-256.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); src=${1:?usage: package.sh SRC DEST}; dest=$(realpath "${2:?usage: package.sh SRC DEST}")
name=zchromium-$(cat "$here/CHROMIUM_VERSION")-linux-x64; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$src/out/release"; mkdir "$tmp/$name"
for f in $("$src/buildtools/linux64/gn" desc . //headless:headless_shell runtime_deps); do
  case $f in ./*|locales/*) cp -r --parents "${f#./}" "$tmp/$name/" ;; esac
done
cp "$src/LICENSE" "$tmp/$name/LICENSE.chromium"
"$src/third_party/llvm-build/Release+Asserts/bin/llvm-strip" "$tmp/$name/headless_shell" 2>/dev/null || true
tar -C "$tmp" -cJf "$dest/$name.tar.xz" "$name"
cd "$dest"; sha256sum "$name.tar.xz" | tee "$name.tar.xz.sha256"
