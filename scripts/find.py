"""Search cleaned text: find.py <file-stem> <regex> [max_hits] [context_chars]"""
import json, re, sys, pathlib
stem, pat = sys.argv[1], re.compile(sys.argv[2], re.I)
n = int(sys.argv[3]) if len(sys.argv) > 3 else 2
ctx = int(sys.argv[4]) if len(sys.argv) > 4 else 220
f = pathlib.Path(__file__).resolve().parent.parent / "data/clean/pretraining" / f"{stem}.jsonl"
hits = 0
for line in open(f):
    r = json.loads(line)
    for m in pat.finditer(r["text"]):
        s = max(0, m.start() - ctx); e = min(len(r["text"]), m.end() + ctx)
        print(f"[{r['doc_id']}] ...{r['text'][s:e]}...".replace("\n", " "))
        hits += 1
        if hits >= n: sys.exit()
