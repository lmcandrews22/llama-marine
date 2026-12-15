# Marine LLM — Phase 0: Data Source Check

*First pass, Dec 2, 2026. Nothing downloaded yet; we only read the websites.*

Key: ✅ good to go · ⚠️ usable with a caveat · ❓ not checked yet

| Source | Status | Format | Size | License | Updates | Use for |
|---|---|---|---|---|---|---|
| **eCFR** (federal rules: 33 CFR boating, 46 CFR vessels, 50 CFR 648/697 fishing) | ✅ | Clean web text; has a developer API and print/PDF | Huge (whole titles); we only need certain parts | US gov work, so public domain | Daily (Title 33 last changed Nov 19, 2026) | RAG mainly; some pretraining |
| **NOAA Coast Pilot** | ✅ license / ❓ text quality | PDFs, downloaded through a map on the site | "Issued in ten volumes" (Volume 1 covers Maine) | NOAA: "free of charge", federal work | **Weekly** | Pretraining + RAG |
| **Navigation Rules** (lights, right of way) | ✅ | One PDF on the NOAA Coast Pilot site; also in eCFR | One handbook | Federal work | Rarely | Pretraining + RAG |
| **NOAA Fisheries species pages** | ⚠️ | Clean web pages, same layout each time (quick facts, biology, habitat, management) | ~300 species | Text is public domain. **Some fish illustrations are owned by others, so we skip images.** | Per species (cod page updated Oct 30, 2026) | Pretraining + RAG |
| **NTSB marine accident reports** | ✅ | PDFs with a summary page each | Dozens per year (37 so far in 2026), going back decades | Federal work | Ongoing | Pretraining |
| **USCG boating accident statistics** | ✅ | Yearly PDF report (2025: 3,890 incidents, 568 deaths) | One report a year | Federal work | Yearly | Pretraining |
| **Maine saltwater rules (Dept. of Marine Resources)** | ⚠️ | Official 2026 PDFs: striped bass, sea-run fish, smelt, groundfish; full rules in the DMR laws section | Several short PDFs plus the full rules | Site footer says "all rights reserved", but **laws and rules can't be copyrighted** (2020 Supreme Court case). The extra tips pages are less clear. | Yearly, plus emergency changes | **RAG only** |
| **Maine freshwater rules (Inland Fisheries & Wildlife)** | ⚠️ | Official state HTML pages plus the 2026 lawbook PDF. Not a private publisher's guide. | One lawbook plus a long list of individual lakes | Same as saltwater. The lawbook mixes law, rules and some educational text. | Yearly (filed with the Secretary of State) | **RAG only** |
| **American Practical Navigator + NGA Sailing Directions** | ❓ | NGA's site wouldn't load for us (failed twice) | One huge book plus dozens of volumes | Federal work (expected) | Rare | Pretraining |
| **Coast Guard Boater's Guide to Federal Requirements** | ❓ | Not found on uscgboating.org's home page | Short guide | Federal work (expected) | Rare | Pretraining + RAG |
| **USCG marine casualty reports** | ❓ | Site blocked us (403) | Unknown | Federal work (expected) | Ongoing | Pretraining |

## What this means

1. **The core is solid.** Federal rules, the Coast Pilot, navigation rules, NOAA species pages and NTSB reports are all free, federal and easy to get.
2. **Maine is fine for RAG.** We use the official rule text, link to the source and show the date. We don't train on it. That's the safest way to handle the "all rights reserved" footer.
3. **Skip images.** Text only. Some fish illustrations belong to other people.
4. **Biggest unknown: is the Coast Pilot PDF clean text, or scanned?** We can only tell by opening one.

## Rough size so far (very rough)

Coast Pilot (~10 volumes) + navigation rules + species pages + NTSB reports + selected federal rules ≈ **several million words**. That's enough for a first pretraining run. The navigation book and Sailing Directions would add a lot more once we can get them.

## Coast Pilot Volume 1: inspected (Dec 2, 2026) ✅

- **File:** `data/raw/pretraining/coast-pilot/CPB1_WEB.pdf`, 7.7 MB, 440 pages, edition dated 29 Nov 2026
- **Text quality:** real, selectable text, not scanned. Reads cleanly.
- **Size:** ~374,000 words. Ten volumes would be roughly **3–4 million words**.
- **What's inside, by chapter (words):**
  - Ch 1 (26k): general info for mariners → **training**
  - Ch 2 (75k): copies of federal navigation rules, e.g. bridge opening times → **RAG** (rules that change)
  - Ch 3–12 (~210k): harbor-by-harbor descriptions, Maine to Cape Cod → **training snapshot + RAG for latest details**
  - Index/front (61k): mostly the place-name index → **throw away**
- **Cleanup needed:**
  - Remove page headers ("29 NOV 2026 U.S. Coast Pilot 1, Chapter 8 · 286")
  - Remove paragraph numbers like "(729)"
  - Re-join lines that are split mid-sentence
  - Drop the index pages

## Coast Guard Boater's Guide: inspected (Dec 2, 2026) ✅

- **File:** `data/raw/pretraining/coast-guard-boaters-guide/boaters-guide-2023.pdf`, 2.5 MB, 49 pages (Nov 2023 edition)
- **Text quality:** clean, plain-English text, not scanned
- **Size:** ~12,900 words. Small, but it's exactly the "what does a boater need to know" material.
- **Use:** training, plus a great source for drafting Q&A pairs (Step 2)

## Federal rule parts: shortlist (checked via the eCFR API, Dec 2, 2026) ✅

One link per part, clean text, current as of yesterday. Example:
`https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-33.xml?part=175` (needs compression turned on)

**Boating rules (RAG, plus some training):**

| Part | What it covers | Words |
|---|---|---|
| 33 CFR 83 | Navigation rules: lights, sound signals, right of way | 10,900 |
| 33 CFR 173 | Boat numbering + accident reporting | 4,400 |
| 33 CFR 175 | Required safety gear: life jackets, flares, etc. | 4,300 |
| 33 CFR 177 | Coast Guard stopping unsafe boats | 1,200 |
| 33 CFR 159 | Marine toilets / sewage | 10,800 |
| 46 CFR 25 | Gear rules for uninspected boats, e.g. fire extinguishers, ventilation | 6,700 |

**Fishing rules (RAG only):**

| Part | What it covers | Words |
|---|---|---|
| 50 CFR 648 | Northeast fisheries: cod, haddock, flounder, etc. (mostly commercial) | 288,000 |
| 50 CFR 697 | Atlantic coastal: striped bass, lobster | 28,300 |
| 50 CFR 635 | Tuna, sharks, swordfish | 72,300 |
| 50 CFR 224 | Endangered species, incl. right whale boat-speed rules | 7,200 |

**Total: ~434,000 words.** Maybe later: safety zones (33 CFR 165), charter boat rules (46 CFR subchapter T), marine VHF radio (47 CFR 80), garbage/oil discharge (33 CFR 151).

## Navigation textbook + Sailing Directions (NGA): on hold ⏸

NGA's site (msi.nga.mil) isn't resolving at all right now, even outside our tools, so it looks like their outage, not a block on us. Plan: retry in a few days. **Not blocking.** The Coast Pilot, navigation rules and Boater's Guide already cover the core seamanship material. If NGA stays down, we skip it for v1 rather than use an unofficial copy.

**Update Dec 3:** the site is back online but in **maintenance mode** ("MSI is currently under maintenance"). The maintenance page lists the files, but every PDF link still returns the maintenance page, not the PDF. The direct links to try once it's back:
- Navigation textbook (Bowditch, 2 volumes): `https://msi.nga.mil/Publications/apology_objects/Bowditch_Vol_1.pdf` and `.../Bowditch_Vol_2.pdf`
- Sailing Directions most useful to US boaters: Pub 140 (North Atlantic), 145 (Nova Scotia & St. Lawrence), 147 + 148 (Caribbean I & II), 153 (Mexico & Central America west coast), 154 (British Columbia). Pattern: `.../apology_objects/publications/Pub147bk.pdf`

## Cleaned pretraining pile (Dec 3, 2026) ✅

Script: `scripts/clean_pretraining.py` → `data/clean/pretraining/<source>.jsonl` + `all_pretraining.jsonl` (everything combined)` (one chunk of up to ~2,000 words per line: `text`, `source`, `title`, `doc_id`). Samples: `data/clean/pretraining/_samples.md`.

| Source | Chunks | Words |
|---|---|---|
| Accident reports (NTSB, 521) | 1,922 | 3,266,857 |
| Coast Pilot (10 volumes; chapter 1 kept once, chapter 2 left for lookup, index + map pages dropped) | 1,109 | 2,086,457 |
| Fish and marine life pages (309) | 331 | 314,401 |
| Coast Guard Boat Crew Seamanship Manual | 115 | 233,197 |
| Coast Guard Boater's Guide | 7 | 12,555 |
| Navigation rules | 6 | 10,479 |
| **Total** | **3,490** | **5,923,946** (~37 MB) |

Known leftovers (small, OK for v1): report cover pages (report numbers, addresses), some table fragments in reports and the manual.

**Test questions (Dec 3):** 60 written in `tests/questions.jsonl` (+ readable `tests/questions.md`), 10 per topic, every answer checked against its source. Last 10 are lookup-only. Verbatim check: 0 appear in the training text. Rule: never put these into the Q&A training pairs.

## Where the data lives (reorganized Dec 3)

```
~/marine-llm/data/
  raw/
    pretraining/                                   ← what the model reads
      coast-pilot/
      accident-reports-national-transportation-safety-board/
      coast-guard-boat-crew-seamanship-manual/
      coast-guard-boaters-guide/
      navigation-rules/
      fish-and-marine-life-pages/
    lookup/                                        ← what the website searches (step 9)
      federal-boating-and-fishing-rules/
      chart-symbols-guide/
      states/maine/{boating,saltwater-fishing,freshwater-fishing}
  clean/
    pretraining/
      coast_pilot.jsonl, accident_reports.jsonl, coast_guard_seamanship_manual.jsonl,
      coast_guard_boaters_guide.jsonl, navigation_rules.jsonl, fish_and_marine_life.jsonl
      all_pretraining.jsonl                        ← all six combined: the training file
```

## Phase 1 download log

| What | Status | Where | Size |
|---|---|---|---|
| Coast Pilot, all 10 volumes (every US coast) | ✅ Dec 2 | `data/raw/pretraining/coast-pilot/` | 73 MB |
| 10 federal rule parts (eCFR snapshot 2026-12-01) | ✅ Dec 2 | `data/raw/lookup/federal-boating-and-fishing-rules/` (navigation rules moved to `data/raw/pretraining/navigation-rules/`) | 3.5 MB |
| Coast Guard Boater's Guide | ✅ Dec 2 | `data/raw/pretraining/coast-guard-*/` | 2.5 MB |
| Coast Guard Boat Crew Seamanship Manual (COMDTINST M16114.5C, 2003; official PDF via UNT gov web archive; since replaced by newer handbooks, but seamanship basics still hold) | ✅ Dec 3 · 898 pages, ~248K words, clean text | `data/raw/pretraining/coast-guard-*/` | 21 MB |
| NOAA U.S. Chart No. 1, 13th ed. (chart symbols + abbreviations) | ✅ Dec 3 · ~27K words, mostly symbol tables → **RAG / glossary**, not pretraining | `data/raw/lookup/chart-symbols-guide/` | 109 MB |
| NOAA species pages (309 species, raw HTML) | ✅ Dec 2 | `data/raw/pretraining/fish-and-marine-life-pages/` | see du |
| NTSB marine reports, 2000–2026 (521 PDFs + `_manifest.jsonl`) | ✅ Dec 3 · real text, ~2.4M words est. (PDFs are copy-protected; needs `cryptography` installed to read) | `data/raw/pretraining/accident-reports-national-transportation-safety-board/` | 660 MB |
| Maine fishing + boating rules | ✅ Dec 2 (by hand; nav-aids page saved as text) | `data/raw/lookup/states/maine/saltwater-fishing/` + `data/raw/lookup/states/maine/freshwater-fishing/` | small |

**Maine files to download by hand** (only needed for the lookup step, so no rush). Save them into `~/marine-llm/data/raw/lookup/states/maine/saltwater-fishing/`:
- 2026 Striped Bass Regulations: https://www.maine.gov/dmr/sites/maine.gov.dmr/files/inline-files/2026_striped_bass_regs%20-%20ADA%20compliant.pdf
- 2026 Sea Run Sportfish Regulations: https://www.maine.gov/dmr/sites/maine.gov.dmr/files/inline-files/2026_searun_regs.pdf
- 2026 Sea Run Smelt Regulations: https://www.maine.gov/dmr/sites/maine.gov.dmr/files/inline-files/2026_smelt_regs_0.pdf
- 2026 Groundfish & Other Finfish: https://www.maine.gov/dmr/sites/maine.gov.dmr/files/inline-files/2026_sportfish_regs_Gabrielle%20Page_0.pdf
- Chapter 55 (tidal river gear rules, now a Word file, amended Aug 10 2026): https://www.maine.gov/dmr/sites/maine.gov.dmr/files/inline-files/CURRENT_Chapter%2055_Gear%20Restrictions_Amended081026.docx

And into `~/marine-llm/data/raw/lookup/states/maine/freshwater-fishing/`:
- 2026 Open Water and Ice Fishing Laws PDF, linked under "Downloads" on https://www.maine.gov/ifw/fishing-boating/fishing/laws-rules/index.html

**Status Dec 2:** all 6 Maine fishing files in place (freshwater lawbook moved to `lookup/states/maine/freshwater-fishing/`).

**Maine boating files to download by hand.** Save them into `~/marine-llm/data/raw/lookup/states/maine/boating/`:
- Maine Boating Laws & Rules: https://www.maine.gov/ifw/docs/maine-boating-laws.pdf
- Stand Up Paddleboard Laws & Rules: https://www.maine.gov/ifw/docs/StandUpPaddleboards.pdf
- Navigational aids rules (web page; save as PDF from the browser): https://www.maine.gov/dacf/parks/water_activities/boating/navigational_aids.shtml

**Skip:** the boat-ed.com "Maine boating handbook". **Also excluded (Dec 3):** `maine-boating-laws.pdf` turned out to be the same Kalkomey handbook ("may not be reproduced… without permission"), so it's moved to `data/excluded/`. Replaced with Maine's actual law: `maine-statute-title12-chapter935-watercraft.pdf` (Title 12, Chapter 935, from legislature.maine.gov, 35 pages). It's made by a private company (copyrighted), even though Maine links to it.

## Next steps

- [x] Download one Coast Pilot volume (Volume 1) and check text quality.
- [x] Find + check the Coast Guard Boater's Guide.
- [x] Shortlist the federal rule parts.
- [ ] Retry NGA in a few days.
- [ ] **Phase 0 done → Phase 1:** download all 10 Coast Pilot volumes (~75 MB), the rule parts, NOAA species pages and NTSB reports, then clean them.
- [ ] Retry the NGA navigation books later, or find another official copy.
- [ ] Find the Coast Guard Boater's Guide PDF.
- [ ] Pick which federal rule parts we need (a short list).
