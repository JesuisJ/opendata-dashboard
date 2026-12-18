#!/bin/sh
# Build _site/: copy site/ (without demo data) and make data/dashboard.json
# with the real pipeline. Any failure exits non-zero and leaves no _site/.
set -eu

OUT="_site"
TMP="build/site.tmp"

rm -rf "$TMP" "$OUT"
trap 'rm -rf "$TMP"; if [ "${OK:-0}" != 1 ]; then rm -rf "$OUT"; fi' EXIT

mkdir -p "$TMP"
cp -R site/. "$TMP/"
rm -rf "$TMP/data/demo"
if [ -n "${HISTORY_IN:-}" ] && [ -n "${HISTORY_OUT:-}" ]; then
  PYTHONPATH=src python -m dashboard.pipeline --out "$TMP" \
    --history-in "$HISTORY_IN" --history-out "$HISTORY_OUT"
else
  PYTHONPATH=src python -m dashboard.pipeline --out "$TMP"
fi
test -s "$TMP/data/dashboard.json"
mv "$TMP" "$OUT"
OK=1
echo "BUILD OK: $OUT"
