# Llama-Marine: A Boating and Fishing Model Built in Three Steps

I took **Llama 3.1 8B** (Meta's base model) and turned it into a boating and fishing assistant in three steps:
**continued pretraining** on 5.9 million words of public government text, **chat training** on 2,069 question-answer
pairs, and a **lookup step (RAG)** over 44 official East Coast boating guides and federal fishing rules.
After every step, the model took the same 60-question test so I could see what each step actually changed.

Everything is built on free, public data. Total GPU cost: **$3.83** on Lambda Cloud (pretraining $2.11 on an RTX A6000, chat training $1.72 on an A100).

## Results

60 questions: 1–50 cover what's in the training text (navigation rules, seamanship, harbors, accident reports, fish);
51–60 are current state and federal rules that **only the lookup** can know.

| Version (same 60 questions) | Right, Q1–50 | Right, Q51–60 | Made-up answers (of 60) |
|---|---|---|---|
| **A**: plain Llama 3.1 8B base | 18 | 5 | 6 |
| **B**: A + continued pretraining | 22 | 3 | 3 |
| **C**: B + chat training | 18 | 1 | 8 |
| **D**: C + lookup (RAG) | **21** | **6** | **4** |
| Meta's own chat model (Llama 3.1 8B Instruct), for comparison | 10 | 2 | 12 |

A and B finish a sentence ("fill-in" form) because base models can't chat yet; C, D and Meta's model answer the
question directly. Grades: right / partly right / wrong / made up, judged on facts only, never on length.

- **Pretraining added knowledge.** B beat A 22 vs. 18 on the in-training questions and made things up half as often.
- **Chat training taught it to talk, at a cost.** C answers like an assistant, but the switch to a new format cost some
  accuracy (18 right). It still beat Meta's own chat model 18 vs. 10, with fewer made-up answers.
- **The lookup helped most where it should.** On current state rules, D went from 1/10 (C) to 6/10, and made-up answers
  fell from 8 to 4. It also shows the source it used.
- **Lookup can mislead.** D got 6 questions worse than C, usually when the retrieved text was nearby but not the answer
  (e.g., a passage about sidelights led it to answer "red" for the wrong light).

Every answer, grade and reason: [`tests/grades/`](tests/grades/) and the scoreboard page [`tests/results.html`](tests/results.html).

## How it was done

1. **Gathered public data.** NOAA Coast Pilot, Coast Guard navigation rules, boater's guide and seamanship manual,
   NTSB marine accident reports and NOAA Fisheries species pages: 5.9 million words, all US government works.
   Sources and licenses are checked in [`data-sources.md`](data-sources.md).
2. **Cleaned it.** Removed page headers, paragraph numbers, index pages and broken line wraps (`clean_pretraining.py`).
3. **Wrote a fixed test first.** 60 questions with answers and sources, never used in training (`tests/questions.md`).
   Every version took it locally in Ollama at temperature 0 (`run_test.py`).
4. **Step 1, continued pretraining (A → B).** One RTX A6000 on Lambda, Unsloth, LoRA r=128 plus the embedding layers
   (1.39B of 9.4B parameters, 15%). 155 steps, 63 minutes ([log](training-logs/step7_pretraining_full_run.md)).
5. **Step 2, chat training (B → C).** 2,069 question-answer pairs drafted by Claude from training passages under strict
   rules (only facts in the passage, with the supporting quote), then checked and de-duplicated, with 100 held back. One A100, LoRA r=32 (84M parameters, 1%), 2 passes, under 2 minutes
   ([log](training-logs/step8_chat_training_full_run.md)).
6. **Step 3, lookup (C → D).** 44 official documents (14 East Coast states' boating and saltwater guides, plus federal rules), cleaned into 1,561 chunks of
   ~300 words, embedded locally with `nomic-embed-text`. For each question, the top 3 chunks are found (filtered to the
   state named, plus federal rules) and placed above the question. No vector database needed at this size: the
   1,561 vectors are one 4.6 MB file searched in plain Python.

## Repo layout

- `data/`: `chat-training/` the Q&A pairs (`chat_train.jsonl`, `chat_holdout.jsonl`), spot checks and how they were made;
  `clean/pretraining/_samples.md` samples of the cleaned text; `clean/lookup/` notes on the lookup files
  (the source PDFs and cleaned text stay local; the scripts rebuild them)
- `scripts/`: small single-purpose scripts
  - `download_core.sh`, `download_ntsb.py`, `download_species.py`: fetch the source documents
  - `clean_pretraining.py`: clean the training text · `make_chat_splits.py`: train / held-back split
  - `lookup_dump_pages.py`, `clean_lookup.py`, `chunk_lookup.py`, `embed_lookup.py`: build the lookup
  - `search_lookup.py`: search it · `version_d.py`: ask version D (search + model)
  - `make_test_questions.py`, `run_test.py`, `run_test_d.py`, `make_results_page.py`: the test and the scoreboard
- `notebooks/`: `step7_pretraining.ipynb`, `step8_chat_training.ipynb` + `train_chat.py` (run on the GPU)
- `ollama/`: the Modelfiles for B and C (the GGUF model files stay local; they're too big for git)
- `tests/`: the 60 questions, every model's answers (`answers/`) and grades (`grades/`)
- `training-logs/`: full logs of both GPU runs · `models.md`: which Ollama name is which version

## Reproduce

Needs [Ollama](https://ollama.com) and Python 3 (`pip install pypdf`).

```bash
# Ask version D a question (needs the lookup built and marine-C-chat-trained in Ollama)
ollama pull nomic-embed-text
python3 scripts/version_d.py "What's the minimum size for summer flounder in New Jersey?"

# Run the 60-question test on any version
python3 scripts/run_test.py marine-C-chat-trained my-run-C question   # A and B use fill_in
python3 scripts/run_test_d.py my-run-D
```

## Next steps

- A blind re-check with fresh, reworded questions to confirm the gains aren't from the familiar test
- Skip the lookup text when the search score is low, so weak matches stop misleading D
- A small local chat page with starter questions, sources and a disclaimer

**Not for navigation or legal use.** Rules change; always check the official source.

## Tools

Llama 3.1 8B, Unsloth, TRL, Hugging Face, Lambda Cloud, Ollama, nomic-embed-text, pypdf, Python.
Built with Claude Code as an AI pair programmer. Llama 3.1 is licensed under the Llama 3.1 Community License (Meta).
