# Marine LLM: which model is which

All models live in Ollama's own folder (`~/.ollama`). The names below are labels (nametags): copying a label costs no extra space.

Renamed Dec 14, 2026 (was `marine-A-plain-llama-base`, `marine-B-pretrained`, `marine-C-chat-trained`). Old answer files in `tests/answers/` still show the old names.

| Version | Ollama label | What it is | Status |
|---|---|---|---|
| **A** | `llama-marine-A-base` | Plain Llama 3.1 8B **base** (raw, can only continue text). Downloaded as `llama3.1:8b-text-q4_K_M`. This is our "before" model and the one we train. | downloaded Dec 3 (label shares the same file, no extra space) |
| **B** | `llama-marine-B-pretrained` | A + step 1 (read the 5.9 million words of boating text). Built by `notebooks/step7_pretraining.ipynb`; Ollama setup file `ollama/Modelfile.version-B-pretrained`. | trained Dec 7 (63 min, Lambda A6000; log in `training-logs/`). In Ollama. Add-on backup: `backups/version-B-pretrained-addon.zip`. 60-question test not run yet. |
| **C** | `llama-marine-C-chat` | B + step 2 (2,069 Q&A pairs, 2 passes). Built by `notebooks/step8_chat_training.ipynb` + `train_chat.py`; Ollama setup file `ollama/Modelfile.version-C-chat-trained`. | trained Dec 10 (2 min, Lambda A100; log in `training-logs/`). In Ollama. Add-on backup: `backups/version-C-chat-trained-addon.zip`. Pass 5 (Dec 10): 19/60 right; Q1-50 18 right vs Meta chat 10. |
| **D** | `llama-marine-C-chat` + lookup | C plus a lookup: it searches 1,561 chunks of East Coast state guides and federal rules, hands the top 3 to C, and shows sources. Same model as C; the lookup is `scripts/version_d.py`. | built Dec 13; pass 6: right 21/50 on Q1-50 (C 18), 6/10 on Q51-60 (C 1), made up 4 vs 8 |
| Bonus | `llama3.1:8b` | Meta's own **chat** version of Llama 3.1 8B (from the last project). Not part of our training; tested only for comparison: Meta's chat training vs ours. | already installed |

From the last project (not used here): `llama-tuned`, `qwen-tuned`, `qwen2.5:7b-instruct`.

## Tests

Every version takes the same 60 questions: `tests/questions.jsonl` (readable: `tests/questions.md`).
- Versions A and B get the fill-in-the-sentence form (they can't chat).
- Versions C, D and the bonus model get the real question.
- Answers are saved per version in `tests/answers/<version>.jsonl`.
