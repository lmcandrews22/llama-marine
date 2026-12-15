"""Build tests/results.html from the answers + grades files (re-run after each new test)."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / "tests"

def load(p):
    return [json.loads(l) for l in open(p)] if p.exists() else []

PASSES = [
    {"key": "pass1", "n": 1, "title": "Pass 1 · Version A (plain Llama) · fill-in questions",
     "model": "marine-A-plain-llama-base (raw Llama 3.1 8B, no chat tuning)",
     "note": "The official version A score: our 'before' number. Fill-ins give the model a running start (the sentence already contains part of the answer), so this format scores higher than the real questions.",
     "rows": load(T / "grades" / "pass1_plain-model_fill-in-questions-A-B.jsonl"), "graded": True,
     "board": "Pass 1 · A: plain Llama · fill-in"},
    {"key": "pass4", "n": 4, "title": "Pass 4 · Version B (after pretraining) · fill-in questions",
     "model": "marine-B-pretrained (Llama 3.1 8B base + 63 minutes reading our 5.9 million words of boating text)",
     "note": "The official version B score. Same fill-ins and settings as pass 1, so this is the fair before/after check on pretraining. Shown right under pass 1 on the scoreboard.",
     "rows": load(T / "grades" / "pass4_pretrained-model_fill-in-questions-B.jsonl"), "graded": True,
     "board": "Pass 4 · B: after pretraining · fill-in"},
    {"key": "pass2", "n": 2, "title": "Pass 2 · Version A (plain Llama) · real questions (demo)",
     "model": "marine-A-plain-llama-base (raw Llama 3.1 8B, no chat tuning)",
     "note": "Demo only, not scored: what 'can't chat yet' looks like. It repeats the question, turns it into a multiple-choice quiz, or writes a fake news story.",
     "rows": load(T / "answers" / "pass2_plain-model_real-questions-C-D.jsonl"), "graded": False},
    {"key": "pass3", "n": 3, "title": "Pass 3 · Bonus: Meta's chat model · real questions",
     "model": "llama3.1:8b (Meta's own chat version, from the last project)",
     "note": "Bonus reference: Meta's general chat training, no boating training. Our version C will be compared against this.",
     "rows": load(T / "grades" / "pass3_meta-chat-model_real-questions-C-D.jsonl"), "graded": True,
     "board": "Pass 3 · Bonus: Meta's chat model · real questions"},
    {"key": "pass5", "n": 5, "title": "Pass 5 · Version C (after chat training) · real questions",
     "model": "marine-C-chat-trained (version B + 2 passes over 2,069 boating Q&A pairs)",
     "note": "The official version C score. Same real questions and settings as pass 3, so this is the fair check: our chat training vs Meta's.",
     "rows": load(T / "grades" / "pass5_chat-trained-model_real-questions-C.jsonl"), "graded": True,
     "board": "Pass 5 · C: after chat training · real questions"},
    {"key": "pass6", "n": 6, "title": "Pass 6 · Version D (C + lookup) · real questions",
     "model": "marine-C-chat-trained + lookup (searches 1,561 chunks of East Coast state guides and federal rules, hands the top 3 to C)",
     "note": "The official version D score. Same model and questions as pass 5; the only change is the reference text C reads before answering.",
     "rows": load(T / "grades" / "pass6_lookup-model_real-questions-D.jsonl"), "graded": True,
     "board": "Pass 6 · D: C + lookup · real questions"},
]
PASSES.sort(key=lambda p: {1: 0, 4: 1, 3: 2, 5: 3, 6: 4, 2: 5}.get(p["n"], p["n"]))
for p in PASSES:
    for r in p["rows"]:
        r["output"] = r["output"][:700] + ("…" if len(r["output"]) > 700 else "")
qs = {json.loads(l)["id"]: json.loads(l) for l in open(T / "questions.jsonl")}
data = {"passes": PASSES, "questions": qs}
html = (T / "results_page_template.html").read_text().replace(
    "__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(T / "results.html").write_text(html)
print(f"wrote tests/results.html ({len(html):,} bytes)")
