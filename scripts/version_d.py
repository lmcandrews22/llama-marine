"""Version D = version C + lookup.

question -> search the state guides / federal rules (search_lookup.py) -> top 3 chunks
         -> version C reads them and answers -> answer + sources (title, page, link)

C was trained on "### Question: / ### Answer:" with no reference text. D uses the same format and adds a
"### Reference:" section in front, so C sees the official text right before the question.

Usage: .venv/bin/python -I scripts/version_d.py "How close can I get to a right whale?"
In code: from version_d import ask; ask("question") -> {"answer", "sources", "chunks"}
"""
import json, pathlib, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from search_lookup import search

MODEL = "marine-C-chat-trained"
K = 3

PROMPT = """Below is a question from a boater or angler, with reference text from official boating guides and fishing rules. Answer it clearly and briefly. Use the reference text if it answers the question. If it doesn't, answer from what you know.

### Reference:
{reference}

### Question:
{question}

### Answer:
"""

def build_prompt(question, hits):
    refs = []
    for n, (score, c) in enumerate(hits, 1):
        refs.append(f"[{n}] {c['state']}: {c['title']} ({c['where']})\n{c['text']}")
    return PROMPT.format(reference="\n\n".join(refs), question=question.strip())

def generate(prompt):
    body = {"model": MODEL, "prompt": prompt, "raw": True, "stream": False,
            "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 300,
                        "stop": ["<|end_of_text|>", "### Question:", "### Reference:"]}}
    req = urllib.request.Request("http://localhost:11434/api/generate", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))["response"].strip()

def ask(question, k=K):
    hits = search(question, k)
    answer = generate(build_prompt(question, hits))
    sources = [{"n": n, "state": c["state"], "title": c["title"], "where": c["where"], "edition": c["edition"],
                "url": c["url"], "score": s} for n, (s, c) in enumerate(hits, 1)]
    return {"answer": answer, "sources": sources, "chunks": [c["chunk_id"] for _, c in hits]}

if __name__ == "__main__":
    r = ask(" ".join(sys.argv[1:]))
    print(r["answer"], "\n\nSources:")
    for s in r["sources"]:
        print(f"  [{s['n']}] {s['state']}: {s['title']}, {s['where']} ({s['edition']})  {s['url']}")
