#!/bin/bash
# Build headless_shell. Run in the container: SRC is the checkout, JOBS the number of compilers.
# FAST=1 leaves out the slow optimisations, for work on the patches. LIMIT, in seconds, stops with 124; the next run goes on.
# TARGET is what to build; "none" only prepares.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); src=${1:?usage: build.sh SRC [JOBS]}; jobs=${2:-$(nproc)}
git config --global --add safe.directory '*'
"$here/scripts/apply.sh" "$src"
cd "$src"; mkdir -p out/release
args=$(cat "$here/args.gn")
[ -z "${FAST:-}" ] || args+=$'\nuse_thin_lto = false\nis_cfi = false\nchrome_pgo_phase = 0'
[ "$args" = "$(cat out/release/args.gn 2>/dev/null || true)" ] || echo "$args" > out/release/args.gn
buildtools/linux64/gn gen out/release
# The licences and the versions of all that is in the browser, for the package.
[ -f out/release/LICENSES.html ] || python3 tools/licenses/licenses.py credits --target-os linux --gn-out-dir out/release \
  --gn-target //headless:headless_shell out/release/LICENSES.html
python3 "$here/scripts/sbom.py" browser . out/release/sbom.spdx.json
target=${TARGET:-headless_shell}
[ "$target" != none ] || exit 0
time timeout -k 5m -s INT "${LIMIT:-0}" third_party/ninja/ninja -C out/release -j "$jobs" "$target"
