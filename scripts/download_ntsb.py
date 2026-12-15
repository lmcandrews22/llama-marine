"""Phase 1: download NTSB marine accident reports (2000 onward).

Uses NTSB's own public list feed (the one their Reports page loads),
saves a manifest (title, date, file) and the PDFs. One request every
1.5 seconds. Safe to re-run: skips PDFs already saved.
Usage: .venv/bin/python -I scripts/download_ntsb.py
"""
import json, time, urllib.request, urllib.parse, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "pretraining" / "accident-reports-national-transportation-safety-board"
OUT.mkdir(parents=True, exist_ok=True)
UA = "marine-llm-research/0.1 (personal learning project)"
BASE = "https://www.ntsb.gov"
DELAY = 1.5
SINCE = "2000"

def get(url, accept=None):
    h = {"User-Agent": UA}
    if accept:
        h["Accept"] = accept
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r:
        return r.read()

# 1. Full list of marine reports.
q = ("$top=5000&$select=Title,Report_x0020_Date_x0020_Adopted,Accident_x0020_Date,"
     "NTSBReportNumber,File/ServerRelativeUrl&$expand=File&$filter=Mode eq 'Marine'")
url = f"{BASE}/investigations/AccidentReports/_api/web/Lists/Reports/items?" + urllib.parse.quote(q, safe="=&$,/")
items = json.loads(get(url, "application/json;odata=nometadata"))["value"]
rows = []
for i in items:
    f = (i.get("File") or {}).get("ServerRelativeUrl")
    d = (i.get("Report_x0020_Date_x0020_Adopted") or "")[:10]
    if f and d >= SINCE:
        rows.append({"title": i.get("Title"), "report_date": d,
                     "accident_date": (i.get("Accident_x0020_Date") or "")[:10],
                     "number": i.get("NTSBReportNumber"), "file": f,
                     "url": BASE + urllib.parse.quote(f)})
(OUT / "_manifest.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
print(f"{len(items)} marine reports listed, {len(rows)} from {SINCE} on", flush=True)

# 2. Download the PDFs.
ok = skip = fail = 0
for n, r in enumerate(rows, 1):
    dest = OUT / r["file"].split("/")[-1].replace(" ", "_")
    if dest.exists() and dest.stat().st_size > 0:
        skip += 1
        continue
    try:
        data = get(r["url"])
        if not data.startswith(b"%PDF"):
            raise ValueError("not a PDF")
        dest.write_bytes(data)
        ok += 1
    except Exception as e:
        fail += 1
        print(f"FAILED {r['file']}: {e}", flush=True)
    if n % 50 == 0:
        print(f"{n}/{len(rows)} done", flush=True)
    time.sleep(DELAY)

print(f"finished: {ok} downloaded, {skip} already had, {fail} failed", flush=True)
