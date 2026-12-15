"""Search the lookup pile: question -> the closest chunks (by meaning).

Usage: .venv/bin/python -I scripts/search_lookup.py "Do kids need life jackets in Florida?" [how_many]
In code: from search_lookup import search; search("question", k=3) -> [(score, chunk), ...]
"""
import array, json, math, pathlib, sys, urllib.request

LOOKUP = pathlib.Path(__file__).resolve().parent.parent / "data" / "clean" / "lookup"
_chunks, _vecs, DIMS = None, None, 768

def _load():
    global _chunks, _vecs
    if _chunks is None:
        _chunks = [json.loads(l) for l in (LOOKUP / "chunks.jsonl").open()]
        _vecs = array.array("f")
        with (LOOKUP / "vectors.f32").open("rb") as f:
            _vecs.fromfile(f, len(_chunks) * DIMS)

def embed_query(q):
    req = urllib.request.Request("http://localhost:11434/api/embed",
                                 data=json.dumps({"model": "nomic-embed-text", "input": ["search_query: " + q]}).encode(),
                                 headers={"Content-Type": "application/json"})
    v = json.load(urllib.request.urlopen(req, timeout=120))["embeddings"][0]
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]

STATES = ["Maine", "New Hampshire", "Massachusetts", "Rhode Island", "Connecticut", "New York", "New Jersey",
          "Delaware", "Maryland", "Virginia", "North Carolina", "South Carolina", "Georgia", "Florida"]
NICKNAMES = {"Jersey": "New Jersey", "Mass": "Massachusetts", "Chesapeake": None, "Carolina": None}

def states_in(question):
    """States the question names ("West Virginia" doesn't count as Virginia)."""
    import re
    found = {s for s in STATES if re.search(rf"(?<!West )(?<!North )(?<!South )(?<!New )\b{s}\b", question, re.I)}
    if re.search(r"\bVirginia\b", question) and "West Virginia" in question and not re.search(r"(?<!West )Virginia", question):
        found.discard("Virginia")
    for nick, st in NICKNAMES.items():
        if st and re.search(rf"\b{nick}\b", question) and not found:
            found.add(st)
    return found

def search(question, k=3, states="auto"):
    """states="auto": if the question names a state, only search that state's chunks + federal ones."""
    _load()
    q = embed_query(question)
    allowed = states_in(question) if states == "auto" else (set(states) if states else set())
    if allowed:
        allowed |= {"Federal"}
    scores = []
    for i in range(len(_chunks)):
        if allowed and _chunks[i]["state"] not in allowed:
            continue
        row = _vecs[i * DIMS:(i + 1) * DIMS]
        scores.append((sum(a * b for a, b in zip(q, row)), i))
    scores.sort(reverse=True)
    return [(round(s, 3), _chunks[i]) for s, i in scores[:k]]

if __name__ == "__main__":
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    for score, c in search(sys.argv[1], k):
        print(f"{score:.3f}  {c['state']} | {c['title']} | {c['where']}")
        print("       " + c["text"][:220].replace("\n", " ") + " ...\n")
