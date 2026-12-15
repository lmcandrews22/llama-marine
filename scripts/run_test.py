"""Ask one model all 60 test questions through the local Ollama server.

Usage:
  .venv/bin/python -I scripts/run_test.py <ollama-model> <label> <mode>
    mode = fill_in   -> raw text continuation (for base models A and B)
           question  -> chat-style question (for C, D and chat models)
           raw_question -> the real question sent as raw text to a base model
                           (shows how a base model behaves when you just "ask" it)
Output: tests/answers/<label>.jsonl
Settings: temperature 0 (same answer every run), short limits so base models stop.
"""
import json, sys, time, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
model, label, mode = sys.argv[1], sys.argv[2], sys.argv[3]
qs = [json.loads(l) for l in open(ROOT / "tests" / "questions.jsonl")]
out = ROOT / "tests" / "answers"
out.mkdir(parents=True, exist_ok=True)

def call(path, body):
    req = urllib.request.Request(f"http://localhost:11434{path}", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())

rows = []
t0 = time.time()
for i, q in enumerate(qs, 1):
    if mode == "fill_in":
        r = call("/api/generate", {"model": model, "prompt": q["fill_in"], "raw": True, "stream": False,
                                   "options": {"temperature": 0, "num_predict": 48, "stop": ["\n\n"]}})
        prompt, text = q["fill_in"], r["response"]
    elif mode == "raw_question":
        r = call("/api/generate", {"model": model, "prompt": q["question"], "raw": True, "stream": False,
                                   "options": {"temperature": 0, "num_predict": 120}})
        prompt, text = q["question"], r["response"]
    else:
        r = call("/api/chat", {"model": model, "stream": False,
                               "messages": [{"role": "user", "content": q["question"]}],
                               "options": {"temperature": 0, "num_predict": 300}})
        prompt, text = q["question"], r["message"]["content"]
    rows.append({"id": q["id"], "topic": q["topic"], "mode": mode, "model": model,
                 "prompt": prompt, "output": text.strip(), "answer_key": q["answer"]})
    if i % 10 == 0:
        print(f"{label}: {i}/60 ({time.time() - t0:.0f}s)", flush=True)

with open(out / f"{label}.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"{label}: done in {time.time() - t0:.0f}s -> tests/answers/{label}.jsonl", flush=True)
