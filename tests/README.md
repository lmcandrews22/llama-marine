# Tests: how this folder works

## The exam
- **60 questions**, numbered 1–60. Every model version takes all 60.
- **Questions 1–50: "in training".** Five topics, 10 each (navigation rules, seamanship and safety, harbors and coastline, accident reports, fish and marine life). The answers are somewhere in the pretraining text.
- **Questions 51–60: "lookup only".** Current rules (Maine, federal fishing and boating rules, chart symbols). The answers are **not** in the training text; only version D (with the website's lookup) can actually know them.
- Each question has **two forms**:
  - **Fill-in (A, B column):** a sentence for the model to finish. Used for versions A and B, which can't chat.
  - **Question (C, D column):** a normal question. Used for versions C, D and Meta's chat model.
- **Never** put these questions into training. They're the exam, not homework.

## Files

| File | What it is |
|---|---|
| `questions.jsonl` | The 60 questions (used by the scripts). Fields: number, id, topic, group, fill_in, question, answer, source |
| `questions.md` | Same questions as a readable table |
| `questions.html` | Same questions as a page |
| `answers/passN_*.jsonl` | What each model said, one file per pass |
| `grades/passN_*.jsonl` | The same answers plus a grade and a one-line reason |
| `results.html` | Scoreboard + every answer |
| `*_template.html` | Page templates; rebuild with `scripts/make_test_questions.py` and `scripts/make_results_page.py` |

## Passes so far (baseline, Dec 3, 2026)

| Pass | Model | Form | Scored? | Right (1–50) | Right (51–60) |
|---|---|---|---|---|---|
| **Pass 1** | Plain Llama base (`marine-A-plain-llama-base`) = **version A** | Fill-in | Yes, the official A score | 18 / 50 | 5 / 10 |
| **Pass 2** | Plain Llama base | Question | No: demo of "can't chat yet" | – | – |
| **Pass 3** | Meta's chat model (`llama3.1:8b`), bonus reference | Question | Yes | 10 / 50 | 2 / 10 |

## The fair comparisons (later)

| Compare | Form | Shows |
|---|---|---|
| **B vs A** | Fill-in | What reading the boating text added |
| **C vs Meta's chat model** | Question | Our boating chat training vs Meta's general chat training |
| **D vs C** | Question | What the lookup adds (watch questions 51–60) |

## Grades
- **Right:** the key fact is correct, in any wording
- **Partly right:** some of it is correct, something missing or off
- **Wrong:** misses it (including "I don't know")
- **Made up:** confidently states false details (tracked separately, because it's the dangerous kind of wrong)

Note: some fill-ins give hints (the sentence holds part of the answer), so fill-in scores run higher than question scores. That's fine for B vs A, since both get the same fill-ins.
