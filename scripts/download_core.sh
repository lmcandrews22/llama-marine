#!/bin/bash
# Phase 1: download Coast Pilot volumes + federal rule parts (eCFR).
# Safe to re-run: skips files that already exist.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
UA="Mozilla/5.0"
DATE="2026-12-01"   # eCFR snapshot date

mkdir -p "$ROOT/data/raw/pretraining/coast-pilot" "$ROOT/data/raw/lookup/federal-boating-and-fishing-rules"

echo "== Coast Pilot"
for n in 1 2 3 4 5 6 7 8 9 10; do
  out="$ROOT/data/raw/pretraining/coast-pilot/CPB${n}_WEB.pdf"
  [ -s "$out" ] && { echo "vol $n: already have"; continue; }
  curl -sfL -A "$UA" --max-time 300 -o "$out" \
    "https://nauticalcharts.noaa.gov/publications/coast-pilot/files/cp$n/CPB${n}_WEB.pdf" \
    && echo "vol $n: ok" || echo "vol $n: FAILED"
  sleep 1
done

echo "== eCFR rule parts (snapshot $DATE)"
for p in 33:83 33:173 33:175 33:177 33:159 46:25 50:648 50:697 50:635 50:224; do
  t=${p%%:*}; n=${p##*:}
  out="$ROOT/data/raw/lookup/federal-boating-and-fishing-rules/${t}-CFR-${n}.xml"
  [ -s "$out" ] && { echo "$t CFR $n: already have"; continue; }
  curl -sf --compressed -A "$UA" --max-time 120 -o "$out" \
    "https://www.ecfr.gov/api/versioner/v1/full/$DATE/title-$t.xml?part=$n" \
    && echo "$t CFR $n: ok" || echo "$t CFR $n: FAILED"
  sleep 1
done

du -sh "$ROOT/data/raw"/*

# note: 33-CFR-83.xml (navigation rules) is moved by hand to data/raw/pretraining/navigation-rules/
