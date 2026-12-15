"""Phase 1: download NOAA Fisheries species pages (raw HTML).

Politely: one request every 2 seconds, honest user agent, respects robots.txt
(species pages are allowed). Safe to re-run: skips pages already saved.
Usage: .venv/bin/python -I scripts/download_species.py
"""
import re, time, urllib.request, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "pretraining" / "fish-and-marine-life-pages"
OUT.mkdir(parents=True, exist_ok=True)
UA = "marine-llm-research/0.1 (personal learning project)"
BASE = "https://www.fisheries.noaa.gov"
DELAY = 2.0

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")

# 1. Collect species links from the directory pages.
slugs = []
for page in range(0, 40):
    html = get(f"{BASE}/species-directory?page={page}")
    found = re.findall(r'href="/species/([a-z0-9-]+)"', html)
    new = [s for s in dict.fromkeys(found) if s not in slugs]
    print(f"directory page {page}: {len(new)} new", flush=True)
    if not new:
        break
    slugs += new
    time.sleep(DELAY)

(OUT / "_species_list.txt").write_text("\n".join(slugs))
print(f"{len(slugs)} species found", flush=True)

# 2. Download each species page.
ok = fail = skip = 0
for i, s in enumerate(slugs, 1):
    f = OUT / f"{s}.html"
    if f.exists() and f.stat().st_size > 0:
        skip += 1
        continue
    try:
        f.write_text(get(f"{BASE}/species/{s}"))
        ok += 1
    except Exception as e:
        fail += 1
        print(f"FAILED {s}: {e}", flush=True)
    if i % 25 == 0:
        print(f"{i}/{len(slugs)} done", flush=True)
    time.sleep(DELAY)

print(f"finished: {ok} downloaded, {skip} already had, {fail} failed", flush=True)
