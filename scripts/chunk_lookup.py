"""Step 9c: cut the cleaned lookup documents into chunks for search.

Reads:  data/clean/lookup/documents.jsonl   (from clean_lookup.py)
Writes: data/clean/lookup/chunks.jsonl
        {chunk_id, doc_id, state, topic, title, edition, url, where, words, text, embed_text}
        embed_text = a one-line label (state | topic | title | page) + the text. The label is what lets a
        "Florida" question find Florida chunks; it's what we'll turn into numbers in the next step.

Number-only chunks (tide tables, sunrise times) are dropped.
Rules: aim for ~300 words, never over 450. Break at paragraph ends. When a new page/section starts and the
chunk already has 150+ words, close it so chunks don't straddle unrelated sections. On PDF pages, repeat the
last short paragraph at the start of the next chunk (overlap) so a rule split across two chunks isn't lost.

Usage: .venv/bin/python -I scripts/chunk_lookup.py
"""
import json, pathlib, re, statistics
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "data" / "clean" / "lookup" / "documents.jsonl"
OUT = ROOT / "data" / "clean" / "lookup" / "chunks.jsonl"
TARGET, MAX, SOFT_MIN, MIN, OVERLAP = 300, 450, 150, 25, 80

def words(t):
    return len(t.split())

def split_long(p, limit=TARGET):
    """A paragraph longer than MAX: cut at sentence (or line) ends into ~TARGET-word pieces."""
    parts = re.split(r"(?<=[.;:!?])\s+(?=[A-Z(•■\d])|\n", p)
    out, cur = [], ""
    for s in parts:
        if cur and words(cur) + words(s) > limit:
            out.append(cur); cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        out.append(cur)
    final = []                                   # last resort: hard cut by word count
    for o in out:
        w = o.split()
        final += [" ".join(w[i:i + limit]) for i in range(0, len(w), limit)] if len(w) > MAX else [o]
    return final

def units(block):
    sep = "\n\n" if "\n\n" in block["text"] else "\n"
    for p in block["text"].split(sep):
        p = p.strip()
        if p:
            yield from (split_long(p) if words(p) > MAX else [p])

def where_label(wheres):
    if wheres[0].startswith("p. "):
        a, b = wheres[0][3:], wheres[-1][3:]
        return f"p. {a}" if a == b else f"pp. {a}-{b}"
    return wheres[0] if len(wheres) == 1 else f"{wheres[0]} … {wheres[-1]}"

def chunk_doc(doc):
    is_pdf = bool(doc["blocks"]) and doc["blocks"][0]["where"].startswith("p. ")
    chunks, cur, cur_where = [], [], []
    def close():
        nonlocal cur, cur_where
        text = "\n\n".join(cur)
        letters = sum(ch.isalpha() for ch in text) / max(1, len(text))
        if words(text) >= MIN and letters >= 0.35:              # < 0.35 = tide / sunrise / number tables
            chunks.append((text, where_label(cur_where)))
        last = cur[-1] if cur else ""
        keep = is_pdf and words(last) <= OVERLAP and words(text) >= SOFT_MIN
        cur, cur_where = ([last], [cur_where[-1]]) if keep else ([], [])
    for block in doc["blocks"]:
        if cur and words("\n\n".join(cur)) >= SOFT_MIN:
            close()                                              # new page/section: start fresh
        for u in units(block):
            if cur and words("\n\n".join(cur)) + words(u) > MAX:
                close()
            cur.append(u)
            if block["where"] not in cur_where:
                cur_where.append(block["where"])
            if words("\n\n".join(cur)) >= TARGET:
                close()
    if cur and not (len(cur) == 1 and chunks and cur[0] in chunks[-1][0]):   # don't emit a pure-overlap tail
        close()
    return chunks

def main():
    docs = [json.loads(l) for l in DOCS.open()]
    out, per_doc = [], Counter()
    for d in docs:
        for i, (text, where) in enumerate(chunk_doc(d)):
            label = f"{d['state']} | {d['topic']} | {d['title']} | {where}"
            out.append({"chunk_id": f"{d['doc_id']}#{i:03d}", "doc_id": d["doc_id"], "state": d["state"],
                        "topic": d["topic"], "title": d["title"], "edition": d["edition"], "url": d["url"],
                        "where": where, "words": words(text), "text": text, "embed_text": f"{label}\n\n{text}"})
            per_doc[d["doc_id"]] += 1
    with OUT.open("w") as f:
        for c in out:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    w = [c["words"] for c in out]
    print(f"{len(out)} chunks from {len(docs)} documents -> {OUT.relative_to(ROOT)}")
    print(f"words per chunk: median {statistics.median(w):.0f}, min {min(w)}, max {max(w)}, "
          f"under 100: {sum(x < 100 for x in w)}, over 400: {sum(x > 400 for x in w)}")
    by_state = Counter(c["state"] for c in out)
    print("by state:", ", ".join(f"{s} {n}" for s, n in by_state.most_common()))
    print("by topic:", ", ".join(f"{s} {n}" for s, n in Counter(c["topic"] for c in out).most_common()))

if __name__ == "__main__":
    main()
