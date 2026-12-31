#!/bin/bash
# Moves the patches and the version of this repository to another Chromium. Needs network and git, not the checkout.
#   scripts/update.sh VERSION
# Ends with 3, and the names of the files, when a patch does not fit; then nothing is changed.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); new=${1:?usage: update.sh VERSION}; old=$(cat "$here/CHROMIUM_VERSION")
[[ $new =~ ^[0-9]+(\.[0-9]+){3}$ ]] || { echo "not a version: $new" >&2; exit 2; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
raw=https://raw.githubusercontent.com
git() { command git -c user.name=update -c user.email=update@localhost -c core.autocrlf=false -c init.defaultBranch=main "$@"; }

# get URL FILE: a file that is not there is taken away, any other trouble ends the script.
get() {
  local code; mkdir -p "$(dirname "$2")"
  code=$(curl -sS --retry 5 --retry-all-errors -o "$2.part" -w '%{http_code}' "$1") || { echo "cannot get $1" >&2; return 1; }
  case $code in 200) mv "$2.part" "$2" ;; 404) rm -f "$2.part" "$2" ;; *) echo "$code for $1" >&2; return 1 ;; esac
}
export -f get
fill() { xargs -P 8 -I{} bash -c 'get "$1/$2" "$2"' _ "$1" {} < ../files; while read -r f; do [ ! -f "$f" ] || chmod +x "$f"; done < ../programs; git add -A; git commit -q --allow-empty -m "$2"; }

# move NAME OLD_URL NEW_URL PATCH...: puts the patches on the new files with a merge of three sides.
move() {
  local name=$1 from=$2 to=$3; shift 3
  mkdir -p "$tmp/$name/repo"; cd "$tmp/$name/repo"; git init -q
  sed -n 's#^+++ b/##p; s#^--- a/##p' "$@" | sort -u > ../files
  awk '/^diff --git /{f=substr($4,3)} /^index .* 100755$/{print f}' "$@" > ../programs # the download loses the mode
  fill "$from" old; git tag old
  for p in "$@"; do git apply --index "$p"; git commit -q -m "$p"; done
  git tag patched; git checkout -q -b moved old; fill "$to" new; git tag start
  if ! git cherry-pick --allow-empty --keep-redundant-commits old..patched > ../log 2>&1; then
    git diff --name-only --diff-filter=U | sed "s#^#$name: #" > ../conflicts
    [ -s ../conflicts ] || { cat ../log >&2; exit 1; }
    cat ../conflicts >> "$tmp/conflicts"; return
  fi
  for c in $(git rev-list --reverse start..HEAD); do
    git diff --no-renames --abbrev=10 "$c^" "$c" > "$tmp/$(basename "$(git log -1 --format=%s "$c")")"
  done
}
skia() { curl -sSf --retry 5 "$raw/chromium/chromium/$1/DEPS" | sed -n "s/^ *'skia_revision': '\([0-9a-f]*\)',/\1/p"; }

a=$(skia "$old"); b=$(skia "$new"); [ -n "$a" ] && [ -n "$b" ]
move chromium "$raw/chromium/chromium/$old" "$raw/chromium/chromium/$new" "$here"/patches/series/*.patch
move skia "$raw/google/skia/$a" "$raw/google/skia/$b" "$here"/patches/skia/*.patch
if [ -f "$tmp/conflicts" ]; then cat "$tmp/conflicts"; exit 3; fi
for d in series skia; do for p in "$here"/patches/$d/*.patch; do cp "$tmp/$(basename "$p")" "$p"; done; done
echo "$new" > "$here/CHROMIUM_VERSION"
sed -i "s/^const Version = .*/const Version = \"$new\"/; s/^const release = .*/const release = Version + \"-1\"/" "$here/download.go"
sed -i "s/Chromium ${old%%.*}\]/Chromium ${new%%.*}]/; s/Chromium-$old-/Chromium-$new-/" "$here/README.md"
echo "moved from $old to $new"
