#!/bin/bash
# Build headless_shell. Run in the container: SRC is the checkout, JOBS the number of compilers.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); src=${1:?usage: build.sh SRC [JOBS]}; jobs=${2:-$(nproc)}
git config --global --add safe.directory '*'
"$here/scripts/apply.sh" "$src"
cd "$src"; mkdir -p out/release
cmp -s "$here/args.gn" out/release/args.gn || cp "$here/args.gn" out/release/args.gn
buildtools/linux64/gn gen out/release
time third_party/ninja/ninja -C out/release -j "$jobs" headless_shell
