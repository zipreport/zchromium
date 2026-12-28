#!/bin/sh
# Prints all test suites with one browser and compares the results with tests/baseline/<name>.
#   scripts/test.sh BROWSER WEB_TESTS PAGEDJS OUT [BASELINE]
# WEB_TESTS: third_party/blink/web_tests of the Chromium checkout. PAGEDJS: a paged.js checkout with dist/.
# CHROME: an unpatched Chrome of the same version, to compare with paged.js itself (optional).
# FEATURES: Blink features to turn on. JOBS: browsers for each suite (default 2).
# Needs Go and poppler-utils. Do not run it beside a build: slow pages end in timeouts.
set -eu
browser=$1 web=$2 pagedjs=$3 out=$4 base=${5:-}
here=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$out"; out=$(cd "$out" && pwd)
(cd "$here/tests/print" && CGO_ENABLED=0 go build -buildvcs=false -o "$out/print" .)
run() { "$out/print" run -browser "$browser" -features "${FEATURES:-}" -j "${JOBS:-2}" "$@"; }
run -suite wpt -root "$web/external/wpt" -out "$out/wpt" &
run -suite blink -root "$web" -out "$out/blink" &
run -suite pagedjs-plain -root "$pagedjs" -out "$out/pagedjs" &
[ -z "${CHROME:-}" ] || "$out/print" run -browser "$CHROME" -suite pagedjs -root "$pagedjs" -out "$out/pagedjs-reference" &
wait
[ -z "${CHROME:-}" ] || echo "paged.js: $("$out/print" words "$out/pagedjs-reference" "$out/pagedjs" | tail -n 1)"
echo "wpt:      $("$out/print" check -suite wpt -root "$web/external/wpt" -out "$out/wpt")"
echo "blink:    $("$out/print" check -suite blink -root "$web" -out "$out/blink")"
echo "features: $("$out/print" features -browser "$browser" -features "${FEATURES:-}" -j "${JOBS:-2}" -root "$here/tests/features" -out "$out/features" | tail -n 1)"
fn=$out/footnotes; mkdir -p "$fn"; python3 "$here/tests/footnotes/gen.py" "$fn"; python3 "$here/tests/footnotes/sweep.py" "$fn"
run -suite dir -root "$fn" -out "$fn/pdf"
for f in "$fn"/pdf/*.html.pdf; do mv "$f" "$fn/$(basename "$f" .html.pdf).pdf"; done
python3 "$here/tests/footnotes/check.py" "$fn" > "$fn/result.txt" || { echo "footnotes: text lost, see $fn/result.txt"; exit 1; }
echo "footnotes: no text lost in $(grep -c . "$fn/result.txt") documents"
rh=$out/running; mkdir -p "$rh"; python3 "$here/tests/running/gen.py" "$rh"
run -suite dir -root "$rh" -out "$rh/pdf"
for f in "$rh"/pdf/*.html.pdf; do mv "$f" "$rh/$(basename "$f" .html.pdf).pdf"; done
python3 "$here/tests/running/check.py" "$rh" > "$rh/result.txt" || { echo "running headers: wrong, see $rh/result.txt"; exit 1; }
echo "running headers: right in $(grep -c . "$rh/result.txt") documents"
pr=$out/references; mkdir -p "$pr"; python3 "$here/tests/references/gen.py" "$pr"
run -suite dir -root "$pr" -out "$pr/pdf"
for f in "$pr"/pdf/*.html.pdf; do mv "$f" "$pr/$(basename "$f" .html.pdf).pdf"; done
python3 "$here/tests/references/check.py" "$pr" > "$pr/result.txt" || { echo "page numbers: wrong, see $pr/result.txt"; exit 1; }
echo "page numbers: right in $(grep -c . "$pr/result.txt") documents"
pg=$out/pages; mkdir -p "$pg"; python3 "$here/tests/pages/gen.py" "$pg"
run -suite dir -root "$pg" -out "$pg/pdf"
for f in "$pg"/pdf/*.html.pdf; do mv "$f" "$pg/$(basename "$f" .html.pdf).pdf"; done
python3 "$here/tests/pages/check.py" "$pg" > "$pg/result.txt" || { echo "page breaks and bleed: wrong, see $pg/result.txt"; exit 1; }
echo "page breaks and bleed: right in $(grep -c . "$pg/result.txt") documents"
st=$out/standin; mkdir -p "$st"; python3 "$here/tests/standin/gen.py" "$st"
run -suite dir -root "$st" -out "$st/pdf"
for f in "$st"/pdf/*.html.pdf; do mv "$f" "$st/$(basename "$f" .html.pdf).pdf"; done
python3 "$here/tests/standin/check.py" "$st" > "$st/result.txt" || { echo "paged.js stand-in: wrong, see $st/result.txt"; exit 1; }
echo "paged.js stand-in: right in $(grep -c . "$st/result.txt") documents"
[ -z "$base" ] || "$out/print" against "$here/tests/baseline/$base" "$out"
