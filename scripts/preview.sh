#!/bin/sh
# Prints a page and makes a picture of each sheet, to look at a template without a window.
#
#   ZCHROMIUM_BIN=PATH scripts/preview.sh PAGE [DIR]
#
# PAGE is a file or an address. DIR (out/preview) gets page.pdf, page.txt, page-1.png ... and sheet.png with all of them.
# DPI sets the size of the pictures (60). ZCHROMIUM_FLAGS adds switches, such as --no-sandbox.
# Needs the programs of poppler, and ImageMagick for sheet.png.
set -eu
page=${1:?usage: preview.sh PAGE [DIR]} dir=${2:-out/preview}
case $page in *://*) ;; *) page=file://$(realpath "$page") ;; esac
mkdir -p "$dir"
rm -f "$dir"/page.pdf "$dir"/page.txt "$dir"/page-*.png "$dir"/sheet.png
# shellcheck disable=SC2086
"${ZCHROMIUM_BIN:?names the browser}" --no-pdf-header-footer --generate-pdf-document-outline --virtual-time-budget=10000 \
  --enable-logging=stderr ${ZCHROMIUM_FLAGS:-} --print-to-pdf="$dir/page.pdf" "$page" 2>&1 | grep CONSOLE | sed 's/.*CONSOLE[^]]*\] */console: /' || true
[ -s "$dir/page.pdf" ] || { echo "nothing was printed: $page" >&2; exit 1; }
pdftotext -layout "$dir/page.pdf" "$dir/page.txt"
pdftoppm -r "${DPI:-60}" -png "$dir/page.pdf" "$dir/page"
pdfinfo "$dir/page.pdf" | grep -E '^(Pages|Page size)'
if command -v montage >/dev/null; then
  montage "$dir"/page-*.png -tile 4x -geometry +6+6 -background '#888' "$dir/sheet.png"
fi
ls "$dir"
