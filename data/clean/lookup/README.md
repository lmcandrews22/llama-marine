# Lookup pile, cleaned and chunked (step 9)

Made Dec 13, 2026. This is the text version D will search before it answers.

| File | What it is |
|---|---|
| `chunks.jsonl` | **The one that matters.** 1,561 chunks of about 300 words each. Each chunk has state, topic, title, edition, link and page, plus the text. |
| `documents.jsonl` | 44 cleaned documents, split by page or section (the in-between step) |
| `pages/` | Raw text of every PDF, page by page (a cache, so cleaning doesn't re-read the PDFs) |

**Scripts** (run in order with `.venv/bin/python -I`)
1. `scripts/lookup_dump_pages.py`: PDF → page text
2. `scripts/clean_lookup.py`: page text, web pages and federal rules → clean documents. The source list, page picks and links are at the top of this file.
3. `scripts/chunk_lookup.py`: documents → chunks

**What's in it** (about 407,000 words)
- Boating handbooks for all 14 states, Maine through Florida
- Saltwater rules for all 14 states
- Federal rules (Coast Guard boat equipment, sanitation, numbering; recreational fishing sections only)
- Chart No. 1 (chart symbols)

**What was left out on purpose**
- Freshwater pages, hunting pages and ads in the combined guides (VA, GA, SC, DE, MD)
- Commercial-only federal fishing sections
- Tide and sunrise tables (just numbers; useless for search)

**Search files** (added Dec 13)
- `vectors.f32`: 768 numbers per chunk (nomic-embed-text), in the same order as chunks.jsonl, 4.8 MB. Made by `scripts/embed_lookup.py` in 39 seconds.
- Try a search: `.venv/bin/python -I scripts/search_lookup.py "your question" 3`
