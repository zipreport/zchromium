#!/bin/bash
# Get the pinned Chromium without history into WORK (about 30 GB). Needs network.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); work=${1:?usage: fetch.sh WORK}; version=$(cat "$here/CHROMIUM_VERSION")
mkdir -p "$work"; cd "$work"
[ -d depot_tools ] || git clone --depth 1 https://chromium.googlesource.com/chromium/tools/depot_tools.git
export PATH="$work/depot_tools:$PATH"
if [ ! -d src/.git ]; then
  git clone --depth 1 --branch "$version" https://chromium.googlesource.com/chromium/src.git src
fi
[ -f .gclient ] || gclient config --unmanaged --name src --custom-var=checkout_pgo_profiles=True https://chromium.googlesource.com/chromium/src.git
gclient sync --no-history --shallow --nohooks
gclient runhooks
