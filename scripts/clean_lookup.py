"""Step 9b: clean the lookup pile (state guides, federal rules, chart symbols) into plain text.

Reads:  data/raw/lookup/...            (PDF text comes from the page cache made by lookup_dump_pages.py)
Writes: data/clean/lookup/documents.jsonl
        one line per document: {doc_id, state, topic, title, edition, url, file, blocks: [{where, text}]}
        "where" is the page number ("p. 12") or section ("§ 175.15") so answers can cite it.

Usage: .venv/bin/python -I scripts/clean_lookup.py
"""
import html, json, pathlib, re, sys, xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from clean_pretraining import drop_repeated_lines, flow   # same helpers we used for pretraining

RAW = ROOT / "data" / "raw" / "lookup"
PAGES = ROOT / "data" / "clean" / "lookup" / "pages"
OUT = ROOT / "data" / "clean" / "lookup" / "documents.jsonl"

def rng(*parts):
    """rng((60, 74), 77) -> {60..74, 77}; page numbers are 1-based like a PDF viewer."""
    out = set()
    for p in parts:
        out |= set(range(p[0], p[1] + 1)) if isinstance(p, tuple) else {p}
    return out

K = "https://assets.kalkomey.com/boater/pdfs/handbook/{}-handbook-entire.pdf"

# file (relative to data/raw/lookup) -> metadata.  keep = which pages to keep (None = all).
SOURCES = {
    # ---------- boating handbooks ----------
    "states/new-hampshire/boating/new-hampshire-boating-handbook.pdf": dict(state="New Hampshire", topic="boating", title="New Hampshire Boater's Handbook", edition="2020", url=K.format("newhampshire")),
    "states/massachusetts/boating/massachusetts-boating-handbook.pdf": dict(state="Massachusetts", topic="boating", title="Boat Massachusetts Handbook", edition="Kalkomey handbook", url=K.format("massachusetts")),
    "states/rhode-island/boating/rhode-island-boating-handbook.pdf": dict(state="Rhode Island", topic="boating", title="Rhode Island Boater's Handbook", edition="2019", url=K.format("rhodeisland")),
    "states/connecticut/boating/connecticut-boaters-guide.pdf": dict(state="Connecticut", topic="boating", title="Connecticut Boater's Guide", edition="current", url="https://portal.ct.gov/-/media/deep/boating/boating_guide/boaters-guide-english-final.pdf"),
    "states/new-york/boating/new-york-boaters-guide-2024.pdf": dict(state="New York", topic="boating", title="New York State Boater's Guide", edition="2024", url="https://parks.ny.gov/recreation/boating/"),
    "states/new-jersey/boating/new-jersey-boating-safety-manual-2026.pdf": dict(state="New Jersey", topic="boating", title="New Jersey Boating Safety Manual", edition="Feb 2026", url="https://nj.gov/njsp/marine-services/"),
    "states/delaware/boating/delaware-boating-handbook.pdf": dict(state="Delaware", topic="boating", title="Delaware Boater's Handbook", edition="Kalkomey handbook", url=K.format("delaware")),
    "states/maryland/boating/maryland-requirements-recreational-vessels.pdf": dict(state="Maryland", topic="boating", title="Maryland State Requirements for Recreational Vessels", edition="current", url="https://dnr.maryland.gov/nrp/Documents/BoatingSafety/recreationvessels.pdf"),
    # combined DWR guide: keep only the Boater's Guide section (registration through other safety concerns)
    "states/virginia/boating/virginia-2026-boating-and-freshwater-guide.pdf": dict(state="Virginia", topic="boating", title="Virginia Boater's Guide (2026 DWR Fishing & Boating guide)", edition="2026", url="https://dwr.virginia.gov/boating/", keep=rng((60, 74))),
    "states/north-carolina/boating/north-carolina-vessel-operators-guide.pdf": dict(state="North Carolina", topic="boating", title="North Carolina Vessel Operator's Guide", edition="2022", url="https://www.ncwildlife.gov/boating"),
    "states/south-carolina/boating/south-carolina-boating-handbook.pdf": dict(state="South Carolina", topic="boating", title="South Carolina Boater's Handbook", edition="Kalkomey handbook", url=K.format("southcarolina")),
    "states/georgia/boating/georgia-boating-handbook.pdf": dict(state="Georgia", topic="boating", title="Georgia Boater's Handbook", edition="Kalkomey handbook", url=K.format("georgia")),
    "states/florida/boating/florida-boating-handbook.pdf": dict(state="Florida", topic="boating", title="Florida Boater's Handbook", edition="Kalkomey handbook", url=K.format("florida")),
    "states/maine/boating/maine-statute-title12-chapter935-watercraft.pdf": dict(state="Maine", topic="boating", title="Maine law, Title 12 Chapter 935: Watercraft", edition="current", url="https://legislature.maine.gov/statutes/12/title12ch935.pdf"),
    "states/maine/boating/StandUpPaddleboards.pdf": dict(state="Maine", topic="boating", title="Maine: Stand-up paddleboard rules", edition="current", url="https://www.maine.gov/ifw/"),
    "states/maine/boating/navigational-aids-rules.md": dict(state="Maine", topic="boating", title="Maine State Aids to Navigation System rules", edition="2001 rules", url="https://www.maine.gov/dacf/parks/water_activities/boating/navigational_aids.shtml"),
    # ---------- saltwater fishing ----------
    "states/new-hampshire/saltwater-fishing/nh-2026-saltwater-digest.pdf": dict(state="New Hampshire", topic="saltwater fishing", title="New Hampshire 2026 Saltwater Fishing Digest", edition="2026", url="https://www.eregulations.com/newhampshire/fishing/saltwater", keep=rng((3, 34))),
    "states/massachusetts/saltwater-fishing/ma-2026-saltwater-limits-poster.pdf": dict(state="Massachusetts", topic="saltwater fishing", title="Massachusetts 2026 recreational saltwater limits (DMF poster)", edition="2026", url="https://www.mass.gov/info-details/recreational-saltwater-fishing-regulations"),
    "states/rhode-island/saltwater-fishing/ri-recreational-minimum-sizes-possession-limits.md": dict(state="Rhode Island", topic="saltwater fishing", title="Rhode Island recreational minimum sizes & possession limits", edition="rev. 11/29/2026", url="https://dem.ri.gov/marinesizes"),
    "states/connecticut/saltwater-fishing/ct-2026-species-regulations.html": dict(state="Connecticut", topic="saltwater fishing", title="Connecticut saltwater species regulations", edition="2026", url="https://portal.ct.gov/deep/fishing/saltwater-fishing-guide/species-regulations"),
    "states/new-york/saltwater-fishing/ny-recreational-saltwater-limits.md": dict(state="New York", topic="saltwater fishing", title="New York recreational saltwater fishing limits", edition="2026", url="https://dec.ny.gov/things-to-do/saltwater-fishing/recreational-fishing-regulations"),
    "states/new-jersey/saltwater-fishing/nj-2026-recreational-size-possession-limits.md": dict(state="New Jersey", topic="saltwater fishing", title="New Jersey 2026 saltwater size & possession limits", edition="Oct 5, 2026", url="https://www.eregulations.com/newjersey/fishing/saltwater/state-size-possession-limits"),
    # Delaware guide mixes freshwater in: keep licenses, PFDs, tidal tables and rules, blue crabs
    "states/delaware/saltwater-fishing/de-2026-fishing-guide.pdf": dict(state="Delaware", topic="saltwater fishing", title="Delaware 2026 Fishing Guide (tidal waters)", edition="2026", url="https://www.eregulations.com/delaware/fishing", keep=rng((6, 8), 13, 15, 17, (20, 22), 24)),
    # Maryland guide: drop nontidal, trout, bass, ponds
    "states/maryland/saltwater-fishing/md-2026-fishing-crabbing-guide.pdf": dict(state="Maryland", topic="saltwater fishing", title="Maryland 2026 Guide to Fishing & Crabbing (tidal waters)", edition="2026", url="https://www.eregulations.com/maryland/fishing", keep=rng(4, 10, (12, 16), (19, 20), (22, 23), 31, (36, 37), (40, 42), (44, 48), 50)),
    "states/virginia/saltwater-fishing/va-recreational-saltwater-rules.html": dict(state="Virginia", topic="saltwater fishing", title="Virginia recreational saltwater fishing rules (VMRC)", edition="April 2026", url="https://webapps.mrc.virginia.gov/public/reports/swrecfishingrules.php"),
    "states/north-carolina/saltwater-fishing/nc-2026-recreational-guide.pdf": dict(state="North Carolina", topic="saltwater fishing", title="North Carolina 2026 recreational fishing guide (DMF)", edition="2026", url="https://www.deq.nc.gov/about/divisions/marine-fisheries"),
    # SC guide is hunting + fishing: keep boating info and the saltwater section
    "states/south-carolina/saltwater-fishing/sc-2026-27-hunting-fishing-guide.pdf": dict(state="South Carolina", topic="saltwater fishing", title="South Carolina 2026-27 Regulations Guide (boating & saltwater)", edition="2026-27", url="https://dnr.sc.gov/regs/pdf/Regs2627.pdf", keep=rng(46, (48, 56))),
    # GA guide is hunting + fishing: keep the saltwater section
    "states/georgia/saltwater-fishing/ga-2026-hunting-fishing-guide.pdf": dict(state="Georgia", topic="saltwater fishing", title="Georgia 2026-27 Saltwater Fishing Regulations", edition="2026-27", url="https://coastalgadnr.org/", keep=rng((82, 90))),
    "states/florida/saltwater-fishing/fl-2026-saltwater-regulations.pdf": dict(state="Florida", topic="saltwater fishing", title="Florida 2026 Saltwater Fishing Regulations (FWC)", edition="July 2026", url="https://www.eregulations.com/florida/fishing/saltwater"),
    "states/maine/saltwater-fishing/2026_sportfish_regs_Gabrielle Page_0.pdf": dict(state="Maine", topic="saltwater fishing", title="Maine 2026 saltwater sportfish rules", edition="2026", url="https://www.maine.gov/dmr/fisheries/recreational"),
    "states/maine/saltwater-fishing/2026_striped_bass_regs - ADA compliant.pdf": dict(state="Maine", topic="saltwater fishing", title="Maine 2026 striped bass rules", edition="2026", url="https://www.maine.gov/dmr/fisheries/recreational"),
    "states/maine/saltwater-fishing/2026_searun_regs.pdf": dict(state="Maine", topic="saltwater fishing", title="Maine 2026 sea-run fish rules", edition="2026", url="https://www.maine.gov/dmr/fisheries/recreational"),
    "states/maine/saltwater-fishing/2026_smelt_regs_0.pdf": dict(state="Maine", topic="saltwater fishing", title="Maine 2026 smelt rules", edition="2026", url="https://www.maine.gov/dmr/fisheries/recreational"),
    "states/maine/saltwater-fishing/CURRENT_Chapter 55_Gear Restrictions_Amended081026.pdf": dict(state="Maine", topic="saltwater fishing", title="Maine DMR Chapter 55: Gear restrictions", edition="amended 2026", url="https://www.maine.gov/dmr/laws-regulations"),
    # ---------- chart symbols ----------
    "chart-symbols-guide/ChartNo1-ed13.pdf": dict(state="Federal", topic="charts", title="U.S. Chart No. 1: chart symbols & abbreviations", edition="13th ed.", url="https://nauticalcharts.noaa.gov/publications/us-chart-1.html", keep=None, lines=True),
}

CFR = {
    "33-CFR-159.xml": "Marine sanitation devices (boat toilets)",
    "33-CFR-173.xml": "Vessel numbering & accident reporting",
    "33-CFR-175.xml": "Boat equipment requirements (life jackets, distress signals)",
    "33-CFR-177.xml": "Unsafe boating conditions",
    "46-CFR-25.xml": "Equipment for uninspected vessels (fire extinguishers, ventilation)",
    "50-CFR-224.xml": "Endangered marine species (incl. right whale approach rules)",
    "50-CFR-635.xml": "Atlantic highly migratory species (tuna, sharks, billfish)",
    "50-CFR-648.xml": "Northeast U.S. fisheries (flounder, sea bass, scup, cod, etc.)",
    "50-CFR-697.xml": "Atlantic coastal fisheries (striped bass, lobster)",
}
REC_ONLY = {"50-CFR-635.xml", "50-CFR-648.xml", "50-CFR-697.xml"}   # mostly commercial: keep sections that mention anglers
REC_HEAD = re.compile(r"(?i)recreational|charter|size (limits|requirements)|minimum fish sizes|possession|"
                      r"retention|fishing season|catch and release|transit|cobia")

AD_LINES = re.compile(r"(?i)progressive casualty|boatus|towboat|get a quote|eregulations\.com|scan the (qr )?code|insurance|"
                      r"advertis|coolbot|explore lake ontario|oswego county|tuition assistance|"
                      r"regulations and seasons|ranger hotline|www\.virginiawildlife\.gov|fishing digest\s*\d+$|^\d+\s*fishnh\.com|"
                      r"^dnr\.maryland\.gov \d+$")

def tidy(t):
    t = t.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("/f_i", "fi").replace("’", "'")
    t = re.sub(r"(/gid\d+)+", "", t)                         # broken-font glyph codes
    t = re.sub(r"[ \t]+", " ", t)
    return t

def clean_pdf(rel, meta):
    pages = json.loads((PAGES / (rel.replace("/", "__") + ".json")).read_text())
    keep = meta.get("keep")
    pages = [tidy(p) for p in pages]
    pages = drop_repeated_lines(pages)                       # running headers / footers
    blocks = []
    for i, p in enumerate(pages, 1):
        if keep and i not in keep:
            continue
        lines = [l for l in p.splitlines() if not AD_LINES.search(l)]
        if meta.get("lines"):                                # chart symbol tables: keep line breaks, drop bare numbers
            text = "\n".join(l.strip() for l in lines if len(l.strip()) > 3 and not re.fullmatch(r"[\d\s.,†]+", l.strip()))
        else:
            text = flow("\n".join(lines))
        if len(text.split()) >= 40:                         # skip blank, photo and ad pages
            blocks.append({"where": f"p. {i}", "text": text})
    return blocks

def md_table_row(header, row):
    cells = [c.strip() for c in row.split("|")]
    if len(cells) != len(header):
        return row.strip()
    first, rest = cells[0], [f"{h}: {c}" for h, c in zip(header[1:], cells[1:]) if c]
    return f"{first}: " + "; ".join(rest) + "."

def clean_md(rel, meta):
    """Markdown (copied from web pages). Table rows become stand-alone lines: 'Fluke: Minimum Size: 19"; Season: ...'."""
    text = (RAW / rel).read_text()
    text = re.sub(r"(?s)^---.*?---\n", "", text)             # front matter
    blocks, section, cur, header = [], "", [], None
    def push():
        if cur and len(" ".join(cur).split()) >= 5:
            blocks.append({"where": section or "page", "text": "\n".join(cur)})
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#"):
            push(); cur = []
            section = s.lstrip("# ").strip()
            continue
        if not s or s.startswith("Source:"):
            continue
        if "|" in s and not re.search(r"\d", s) and len(re.findall(r"(?i)\b(species|size|limit|season)\b", s)) >= 2:
            header = [c.strip() for c in s.split("|")]
            continue
        if "|" in s:
            s = md_table_row(header, s) if header and len(header) == len(s.split("|")) else s.replace(" | ", " — ")
        cur.append(s)
    push()
    return blocks

class Html2Text(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "noscript", "form", "button", "select"}
    def __init__(self):
        super().__init__(); self.out, self.skip, self.cells = [], 0, None
    def handle_starttag(self, t, a):
        if t in self.SKIP: self.skip += 1
        elif t == "tr": self.cells = []
        elif t in ("td", "th") and self.cells is not None: self.cells.append("")
        elif t in ("hr", "h1", "h2", "h3", "h4"): self.out.append("\n@@SPLIT@@\n")   # new section
        elif t in ("p", "br", "li", "div", "table"): self.out.append("\n")
    def handle_endtag(self, t):
        if t in self.SKIP: self.skip -= 1
        elif t == "tr" and self.cells is not None:
            cells = [re.sub(r"\s+", " ", c).strip() for c in self.cells]
            self.out.append("\n" + " | ".join(c for c in cells if c) + "\n"); self.cells = None
        elif t in ("p", "li", "h1", "h2", "h3", "h4"): self.out.append("\n")
    def handle_data(self, d):
        if self.skip > 0: return
        if self.cells is not None and self.cells: self.cells[-1] += d
        else: self.out.append(d)

def clean_html(rel, meta):
    p = Html2Text(); p.feed((RAW / rel).read_text(errors="ignore"))
    text = tidy(html.unescape("".join(p.out)))
    text = re.sub(r"\.{4,}", " — ", text)                    # "Cast Net........License" leaders
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    lines = [l for i, l in enumerate(lines) if not (l == "@@SPLIT@@" and i and lines[i - 1] == "@@SPLIT@@")]
    if "connecticut" in rel:                                 # page chrome before the content / after it
        start = next(i for i, l in enumerate(lines) if l.startswith("Current marine recreational"))
        end = next((i for i, l in enumerate(lines) if re.match(r"(?i)^(related links|connect with us|state of connecticut)", l)), len(lines))
        lines = lines[start:end]
    if "virginia" in rel:
        start = next(i for i, l in enumerate(lines) if l.startswith("Important Information"))
        lines = lines[start:]
    # one block per section (CT: <h3> per species; VA: <hr> between species). Section title = its first line.
    blocks = []
    for seg in "\n".join(lines).split("@@SPLIT@@"):
        seg_lines = [l for l in seg.splitlines() if l.strip()]
        if seg_lines:
            blocks.append({"where": seg_lines[0][:80], "text": "\n".join(seg_lines)})
    return [b for b in blocks if len(b["text"].split()) >= 10]

def clean_cfr(name):
    root = ET.parse(RAW / "federal-boating-and-fishing-rules" / name).getroot()
    blocks = []
    for sec in root.iter("DIV8"):
        if sec.get("TYPE") != "SECTION":
            continue
        head = " ".join((sec.findtext("HEAD") or "").split())
        paras = [" ".join("".join(p.itertext()).split()) for p in sec if p.tag in ("P", "FP", "NOTE", "GPOTABLE", "EXTRACT")]
        body = "\n\n".join(p for p in paras if p)
        if name in REC_ONLY and not REC_HEAD.search(head):   # mostly commercial: keep angler-facing sections only
            continue
        if "[Reserved]" in head or len(body.split()) < 15:
            continue
        blocks.append({"where": head.split(" ", 2)[0] + " " + head.split(" ", 2)[1] if head.startswith("§") else head, "text": f"{head}\n\n{body}"})
    return blocks

def main():
    docs = []
    for rel, meta in SOURCES.items():
        ext = rel.rsplit(".", 1)[1]
        blocks = {"pdf": clean_pdf, "md": clean_md, "html": clean_html}[ext](rel, meta)
        info = {k: v for k, v in meta.items() if k not in ("keep", "lines")}
        docs.append({"doc_id": pathlib.Path(rel).stem.lower().replace(" ", "-"), **info, "file": rel, "blocks": blocks})
    for name, subject in CFR.items():
        part = name.replace(".xml", "").replace("-", " ").replace("CFR", "CFR Part")
        docs.append({"doc_id": name.replace(".xml", "").lower(), "state": "Federal", "topic": "federal rules",
                     "title": f"{part}: {subject}", "edition": "eCFR, Dec 2026",
                     "url": f"https://www.ecfr.gov/current/title-{name.split('-')[0]}/part-{name.split('-')[2].split('.')[0]}",
                     "file": f"federal-boating-and-fishing-rules/{name}", "blocks": clean_cfr(name)})
    with OUT.open("w") as f:
        for d in docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    total = 0
    for d in docs:
        w = sum(len(b["text"].split()) for b in d["blocks"]); total += w
        print(f"{w:7d} words {len(d['blocks']):4d} blocks  {d['state']:15s} {d['title'][:60]}")
    print(f"{total:7d} words total, {len(docs)} documents -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
