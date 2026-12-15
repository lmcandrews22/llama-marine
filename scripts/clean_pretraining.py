"""Phase 1b: clean the 6 pretraining sources into JSONL.

Output: data/clean/pretraining/<source>.jsonl
Each line: {"text", "source", "title", "doc_id"}
Long documents are split into chunks of ~2,000 words on paragraph breaks.

Usage: .venv/bin/python -I scripts/clean_pretraining.py [source ...]
  sources: coast_pilot ntsb seamanship_manual boaters_guide nav_rules species
"""
import hashlib, html, json, re, sys, statistics, pathlib, xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from multiprocessing import Pool

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "clean" / "pretraining"
CHUNK_WORDS = 2000

# ---------- shared helpers ----------

def read_pdf_pages(path):
    import logging
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    from pypdf import PdfReader
    r = PdfReader(str(path))
    if r.is_encrypted:
        r.decrypt("")
    return [(p.extract_text() or "") for p in r.pages]

PAGE_NUM = re.compile(r"^(page\s+)?[A-Z]?-?\d{1,4}(\s*-\s*\d{1,4})?(\s+of\s+\d+)?$", re.I)
LEADERS = re.compile(r"(\.\s*){5,}|(�\s*){3,}|(_\s*){5,}")

def norm_line(l):
    return re.sub(r"\d+", "#", l.strip().lower())

def drop_repeated_lines(pages, min_frac=0.3):
    """Remove headers/footers: lines that show up on many pages of one document."""
    if len(pages) < 4:
        return pages
    counts = Counter()
    for p in pages:
        counts.update({norm_line(l) for l in p.splitlines() if l.strip()})
    limit = max(3, int(len(pages) * min_frac))
    bad = {k for k, c in counts.items() if c >= limit and len(k) < 120}
    return ["\n".join(l for l in p.splitlines() if norm_line(l) not in bad) for p in pages]

def flow(text):
    """Re-join lines broken mid-sentence; keep real paragraph breaks."""
    lines = [l.strip() for l in text.splitlines()]
    lines = [l for l in lines if l and len(l) > 2 and not PAGE_NUM.match(l) and not LEADERS.search(l)
             and not re.fullmatch(r"(\d{1,3}°\s*\d*'?\s*[NSEW]\s*)+", l)]   # map letters / coordinates
    if not lines:
        return ""
    widths = [len(l) for l in lines if len(l) > 20]
    typical = statistics.median(widths) if widths else 60
    paras, cur = [], ""
    for i, l in enumerate(lines):
        if not cur:
            cur = l
            continue
        prev_short = len(cur.split("\n")[-1]) < 0.7 * typical
        ends_sentence = cur.endswith((".", ":", "?", "!", '"', "”"))
        if cur.endswith("-") and l[:1].islower():
            cur = cur[:-1] + l                       # de-hyphenate
        elif l[:1].islower() or not (ends_sentence or prev_short):
            cur += " " + l                            # same sentence continues
        else:
            paras.append(cur)
            cur = l
    paras.append(cur)
    out = "\n\n".join(re.sub(r"\s{2,}", " ", p) for p in paras)
    return out.strip()

def chunk(text, size=CHUNK_WORDS):
    paras = [p for p in text.split("\n\n") if p.strip()]
    chunks, cur, n = [], [], 0
    for p in paras:
        w = len(p.split())
        if cur and n + w > size:
            chunks.append("\n\n".join(cur))
            cur, n = [], 0
        cur.append(p)
        n += w
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks

def records(source, title, doc_id, text, min_words=40):
    out = []
    for i, c in enumerate(chunk(text)):
        if len(c.split()) >= min_words:
            out.append({"text": c, "source": source, "title": title, "doc_id": f"{doc_id}#{i}"})
    return out

# ---------- Coast Pilot ----------

CP_HEADER = re.compile(r"U\.S\. Coast Pilot \d+, Chapter (\d+)")

def clean_coast_pilot_volume(path):
    vol = int(re.search(r"CPB(\d+)", path.name).group(1))
    pages = read_pdf_pages(path)
    by_ch = {}
    for p in pages:
        m = CP_HEADER.search(p)
        if not m or "Chart Coverage in Coast Pilot" in p:
            continue                       # front matter, index, appendix, chart-coverage map pages
        ch = int(m.group(1))
        if ch == 2 or (ch == 1 and vol != 1):
            continue                       # ch 2 = copied rules (lookup pile); ch 1 is identical in every volume
        lines = [l for l in p.splitlines() if not CP_HEADER.search(l)]
        by_ch.setdefault(ch, []).append("\n".join(lines))
    recs = []
    for ch, chpages in sorted(by_ch.items()):
        raw = "\n".join(chpages)
        raw = re.sub(r"(?m)^\s*\((\d+)\)\s*", "\n\n", raw)      # (729) paragraph markers -> breaks
        text = "\n\n".join(flow(block) for block in raw.split("\n\n") if block.strip())
        first = next((l.strip() for l in chpages[0].splitlines()
                      if len(l.strip()) > 3 and "°" not in l), "")
        recs += records("coast_pilot", f"Coast Pilot {vol}, Chapter {ch}: {first}", f"cp{vol}-ch{ch}", text)
    return recs

# ---------- generic PDF (NTSB, manual, guide) ----------

def clean_generic_pdf(args):
    path, source, title, skip_until = args
    pages = read_pdf_pages(path)
    if skip_until:
        idx = next((i for i, p in enumerate(pages) if re.search(skip_until, p)), 0)
        pages = pages[idx:]
    pages = drop_repeated_lines(pages)
    text = flow("\n".join(p for p in pages if p.strip()))      # flow across page breaks
    text = re.sub(r"(?m)^CH-\d+\s*$", "", text)
    return records(source, title, path.stem, text)

# ---------- Navigation rules (eCFR XML) ----------

def clean_nav_rules():
    tree = ET.parse(RAW / "pretraining" / "navigation-rules" / "33-CFR-83.xml")
    parts = []
    for el in tree.iter():
        if el.tag in ("HEAD", "P", "FP"):
            t = re.sub(r"\s+", " ", "".join(el.itertext())).strip()
            if t:
                parts.append(t)
    text = "\n\n".join(parts)
    return records("nav_rules", "Navigation Rules (33 CFR Part 83)", "33cfr83", text)

# ---------- NOAA species pages ----------

class TextOnly(HTMLParser):
    BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "li", "br", "tr", "section", "dd", "dt"}
    def __init__(self):
        super().__init__()
        self.parts, self.skip, self.in_main = [], 0, False
    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True
        if tag in ("script", "style", "noscript", "svg", "figure", "nav", "button"):
            self.skip += 1
        if tag in self.BLOCK:
            self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg", "figure", "nav", "button") and self.skip:
            self.skip -= 1
        if tag == "main":
            self.in_main = False
        if tag in self.BLOCK:
            self.parts.append("\n")
    def handle_data(self, data):
        if self.in_main and not self.skip:
            self.parts.append(data)

SPECIES_HEADERS = ("About the Species", "About", "Population Status", "Appearance", "Biology",
                   "Where They Live", "Fishery Management", "Harvest", "Scientific Classification",
                   "Seafood Facts", "Population", "Fishing Rate", "Habitat Impact", "Bycatch",
                   "Availability", "Source", "Taste", "Texture")

def tidy_species(lines):
    # glue stray punctuation lines (",") onto the previous line
    out = []
    for l in lines:
        if out and (re.fullmatch(r"[,;.)]+", l) or l.startswith((",", ";"))):
            out[-1] = out[-1].rstrip() + l
        elif out and out[-1].endswith(","):
            out[-1] = out[-1] + " " + l
        else:
            out.append(l)
    out = [l for l in out if not re.match(r"^(Learn|Read|See|Find|Explore) (about|more|the|our|all)\b", l, re.I)]
    # Quick Facts: pair "label" + "value" lines until the first long line or section header
    res, i = [], 0
    if out and out[0] == "Quick Facts":
        res.append("Quick Facts")
        i = 1
        while i + 1 < len(out) and len(out[i]) < 40 and out[i] not in SPECIES_HEADERS and len(out[i + 1]) < 600:
            res.append(f"{out[i]}: {out[i + 1]}")
            i += 2
    TAXA = {"Kingdom", "Phylum", "Class", "Order", "Family", "Genus", "Species", "Subspecies"}
    rest = out[i:]
    j = 0
    while j < len(rest):
        l = rest[j]
        if l in TAXA and j + 1 < len(rest):
            res.append(f"{l}: {rest[j + 1]}")       # Kingdom: Animalia
            j += 2
            continue
        if l in SPECIES_HEADERS:
            res.append("")          # blank line before each section header
        res.append(l)
        j += 1
    return [l.rstrip(",") if l.endswith(",") else l for l in res]

def clean_species_page(path):
    p = TextOnly()
    p.feed(path.read_text(errors="replace"))
    lines = [re.sub(r"\s+", " ", html.unescape(l)).strip() for l in "".join(p.parts).splitlines()]
    lines = [l for l in lines if l]
    def section(start, stop):
        try:
            a = next(i for i, l in enumerate(lines) if l.startswith(start))
        except StopIteration:
            return []
        b = next((i for i in range(a + 1, len(lines)) if any(lines[i].startswith(s) for s in stop)), len(lines))
        return lines[a:b]
    keep = section("Quick Facts", ["Featured News", "Related Species", "Seafood Facts", "More Information"])
    keep += section("Seafood Facts", ["Nutrition Facts", "More Information", "Seafood News"])
    keep = [l for l in keep if not re.match(r"^(Credit|Photo|Image|Illustration)\b", l, re.I)
            and "Credit:" not in l
            and l.lower() not in ("read more", "show more", "learn more", "view all")]
    keep = tidy_species(keep)
    name = lines[0] if lines else path.stem
    hdr = next((l for l in lines[:15] if len(l) < 60 and l not in ("Species Directory",)), path.stem.replace("-", " ").title())
    text = "\n".join(keep)
    return records("species", hdr, f"species-{path.stem}", text, min_words=60)

# ---------- main ----------

def write(name, recs):
    OUT.mkdir(parents=True, exist_ok=True)
    seen, kept = set(), []
    for r in recs:
        h = hashlib.md5(r["text"].encode()).hexdigest()
        if h not in seen:
            seen.add(h)
            kept.append(r)
    with open(OUT / f"{name}.jsonl", "w") as f:
        for r in kept:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    words = sum(len(r["text"].split()) for r in kept)
    print(f"{name}: {len(kept)} chunks, {words:,} words", flush=True)
    return words

def main(which):
    total = 0
    with Pool() as pool:
        if "coast_pilot" in which:
            vols = sorted((RAW / "pretraining" / "coast-pilot").glob("CPB*_WEB.pdf"))
            total += write("coast_pilot", [r for rs in pool.map(clean_coast_pilot_volume, vols) for r in rs])
        if "ntsb" in which:
            man = {json.loads(l)["file"].split("/")[-1].replace(" ", "_"): json.loads(l)
                   for l in (RAW / "pretraining" / "accident-reports-national-transportation-safety-board" / "_manifest.jsonl").read_text().splitlines()}
            jobs = [(f, "ntsb", man.get(f.name, {}).get("title", f.stem), None)
                    for f in sorted((RAW / "pretraining" / "accident-reports-national-transportation-safety-board").glob("*.pdf"))]
            total += write("accident_reports", [r for rs in pool.map(clean_generic_pdf, jobs, chunksize=4) for r in rs])
        if "seamanship_manual" in which:
            f = RAW / "pretraining" / "coast-guard-boat-crew-seamanship-manual" / "boat-crew-seamanship-manual-M16114.5C-2003.pdf"
            total += write("coast_guard_seamanship_manual", clean_generic_pdf((f, "seamanship_manual",
                           "Coast Guard Boat Crew Seamanship Manual", r"Chapter 1\s*[–-]")))
        if "boaters_guide" in which:
            f = RAW / "pretraining" / "coast-guard-boaters-guide" / "boaters-guide-2023.pdf"
            total += write("coast_guard_boaters_guide", clean_generic_pdf((f, "boaters_guide",
                           "A Boater's Guide to the Federal Requirements for Recreational Boats", None)))
        if "nav_rules" in which:
            total += write("navigation_rules", clean_nav_rules())
        if "species" in which:
            pages = sorted((RAW / "pretraining" / "fish-and-marine-life-pages").glob("*.html"))
            total += write("fish_and_marine_life", [r for rs in pool.map(clean_species_page, pages) for r in rs])
    print(f"TOTAL this run: {total:,} words", flush=True)
    combine()

def combine():
    """Merge every per-source file into one training file."""
    parts = sorted(p for p in OUT.glob("*.jsonl") if p.name != "all_pretraining.jsonl")
    with open(OUT / "all_pretraining.jsonl", "w") as out:
        for p in parts:
            out.write(p.read_text())
    n = sum(1 for _ in open(OUT / "all_pretraining.jsonl"))
    print(f"all_pretraining.jsonl: {n} chunks from {len(parts)} sources", flush=True)

if __name__ == "__main__":
    all_sources = ["coast_pilot", "ntsb", "seamanship_manual", "boaters_guide", "nav_rules", "species"]
    main(sys.argv[1:] or all_sources)
