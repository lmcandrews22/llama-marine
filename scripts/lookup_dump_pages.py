"""Step 9a: dump every lookup PDF to per-page text (cache for cleaning).

Output: data/clean/lookup/pages/<relative-path-with-__>.json  ->  ["page 1 text", "page 2 text", ...]
Usage: .venv/bin/python -I scripts/lookup_dump_pages.py
"""
import json, logging, pathlib, sys
from multiprocessing import Pool

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "lookup"
OUT = ROOT / "data" / "clean" / "lookup" / "pages"
SKIP = ["freshwater-fishing"]          # boating + saltwater only

def dump(path):
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    from pypdf import PdfReader
    out = OUT / (str(path.relative_to(RAW)).replace("/", "__") + ".json")
    if out.exists():
        return f"cached {path.name}"
    try:
        r = PdfReader(str(path))
        if r.is_encrypted:
            r.decrypt("")
        pages = []
        for p in r.pages:
            try:
                pages.append(p.extract_text() or "")
            except Exception as e:
                pages.append("")
        out.write_text(json.dumps(pages))
        words = sum(len(p.split()) for p in pages)
        return f"{len(pages):4d} pages {words:7d} words  {path.relative_to(RAW)}"
    except Exception as e:
        return f"FAILED {path.relative_to(RAW)}: {e}"

if __name__ == "__main__":
    pdfs = sorted(p for p in RAW.rglob("*.pdf") if not any(s in p.parts for s in SKIP))
    pdfs.sort(key=lambda p: -p.stat().st_size)          # big ones first
    with Pool(6) as pool:
        for line in pool.imap_unordered(dump, pdfs):
            print(line, flush=True)
