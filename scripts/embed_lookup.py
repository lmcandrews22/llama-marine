"""Step 9d: turn every lookup chunk into 768 numbers (its "meaning fingerprint") with nomic-embed-text in Ollama.

Reads:  data/clean/lookup/chunks.jsonl
Writes: data/clean/lookup/vectors.f32        768 float32 numbers per chunk, same order as chunks.jsonl,
                                              scaled to length 1 so "closeness" is a simple multiply-and-add
        data/clean/lookup/vectors_info.json  model name, count, size, date

nomic-embed-text wants a label in front of each text: "search_document: " for chunks we store,
"search_query: " for questions (see search_lookup.py).

Usage: .venv/bin/python -I scripts/embed_lookup.py      (Ollama must be running)
"""
import array, datetime, json, math, pathlib, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOOKUP = ROOT / "data" / "clean" / "lookup"
MODEL, DIMS, BATCH = "nomic-embed-text", 768, 32

def embed(texts):
    req = urllib.request.Request("http://localhost:11434/api/embed",
                                 data=json.dumps({"model": MODEL, "input": texts, "keep_alive": "1m"}).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))["embeddings"]

def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]

def main():
    chunks = [json.loads(l) for l in (LOOKUP / "chunks.jsonl").open()]
    out = array.array("f")
    start = time.time()
    for i in range(0, len(chunks), BATCH):
        batch = ["search_document: " + c["embed_text"] for c in chunks[i:i + BATCH]]
        for v in embed(batch):
            assert len(v) == DIMS
            out.extend(unit(v))
        done = min(i + BATCH, len(chunks))
        if done % (BATCH * 10) == 0 or done == len(chunks):
            print(f"{done}/{len(chunks)} chunks  ({time.time() - start:.0f}s)", flush=True)
    with (LOOKUP / "vectors.f32").open("wb") as f:
        out.tofile(f)
    info = {"model": MODEL, "dims": DIMS, "count": len(chunks), "normalized": True,
            "prefix": "search_document: ", "made": datetime.date.today().isoformat(),
            "seconds": round(time.time() - start)}
    (LOOKUP / "vectors_info.json").write_text(json.dumps(info, indent=2))
    print(json.dumps(info))

if __name__ == "__main__":
    main()
