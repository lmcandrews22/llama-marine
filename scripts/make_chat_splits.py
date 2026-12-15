"""Step 8: merge the checked Q&A pairs + top-up, hold back 100, write the 2 training files.
   .venv/bin/python -I scripts/make_chat_splits.py
"""
import json, random, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data" / "chat-training"
rows = [json.loads(l) for l in open(D / "working" / "clean_pairs.jsonl")]
top = D / "working" / "clean_topup.jsonl"
if top.exists(): rows += [json.loads(l) for l in open(top)]
random.seed(3407); random.shuffle(rows)
hold, train = rows[:100], rows[100:]
for name, part in [("chat_train.jsonl", train), ("chat_holdout.jsonl", hold)]:
    with open(D / name, "w") as f:
        for r in part: f.write(json.dumps({"q": r["q"], "a": r["a"], "id": r["id"]}, ensure_ascii=False) + "\n")
print(f"train {len(train)}  held back {len(hold)}  ->", D)
