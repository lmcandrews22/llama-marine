"""Ask version D (C + lookup) all 60 test questions. Same output format as run_test.py, plus the sources.

Usage: .venv/bin/python -I scripts/run_test_d.py pass6_lookup-model_real-questions-D
"""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from version_d import ask, MODEL

ROOT = pathlib.Path(__file__).resolve().parent.parent
label = sys.argv[1]
qs = [json.loads(l) for l in open(ROOT / "tests" / "questions.jsonl")]
rows, t0 = [], time.time()
for i, q in enumerate(qs, 1):
    r = ask(q["question"])
    rows.append({"id": q["id"], "topic": q["topic"], "mode": "question+lookup", "model": MODEL + " + lookup",
                 "prompt": q["question"], "output": r["answer"], "answer_key": q["answer"],
                 "sources": [f"{s['state']}: {s['title']}, {s['where']}" for s in r["sources"]],
                 "chunks": r["chunks"]})
    if i % 10 == 0:
        print(f"{label}: {i}/60 ({time.time() - t0:.0f}s)", flush=True)
with open(ROOT / "tests" / "answers" / f"{label}.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"{label}: done in {time.time() - t0:.0f}s -> tests/answers/{label}.jsonl", flush=True)
