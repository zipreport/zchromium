#!/bin/bash
# Pack what headless_shell needs at run time, with a SHA-256 and the list of its components.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); src=${1:?usage: package.sh SRC DEST}; dest=$(realpath "${2:?usage: package.sh SRC DEST}")
name=zchromium-$(cat "$here/CHROMIUM_VERSION")-linux-x64; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$src/out/release"; mkdir "$tmp/$name"
for f in $("$src/buildtools/linux64/gn" desc . //headless:headless_shell runtime_deps); do
  case $f in
    gen/*|pyproto/*|../*|*mock_icd*|*VkLayer_khronos_validation*) ;; # sources and graphics debugging
    *) cp -r --parents "${f#./}" "$tmp/$name/" ;;
  esac
done
# Not in the list of files: --print-to-pdf needs the first, "hyphens: auto" the second.
cp headless_command_resources.pak "$tmp/$name/"
rm -rf "$tmp/$name/hyphen-data"; cp -r hyphen-data "$tmp/$name/"
[ -f "$tmp/$name/icudtl.dat" ] || { echo "icudtl.dat is not in the list of files" >&2; exit 1; }
cp "$src/LICENSE" "$tmp/$name/LICENSE.chromium"
cp LICENSES.html sbom.spdx.json "$tmp/$name/"
cp sbom.spdx.json "$dest/$name.spdx.json"
"$src/third_party/llvm-build/Release+Asserts/bin/llvm-strip" "$tmp/$name/headless_shell" 2>/dev/null || true
# The Go package reads gzip without another library.
tar -C "$tmp" -c "$name" | gzip -9n > "$dest/$name.tar.gz"
cd "$dest"; sha256sum "$name.tar.gz" | tee "$name.tar.gz.sha256"
