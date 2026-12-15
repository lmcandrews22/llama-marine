# Step 7 full pretraining run (Version B) — Dec 7, 2026

- Machine: Lambda 1x RTX A6000 ($1.09/hr), clean workspace (uv), Unsloth
- Data: all_pretraining.jsonl, 3,486 bites -> 6,412 pieces (max 1,200 words each), all 5,915,729 words kept
- 155 steps, 63 minutes, average loss 1.767
- Trainable: 1,386,217,472 of 9,416,478,720 (14.72%): add-on size 128 + word-meaning tables

| Step | Loss |
|---|---|
| 5 | 2.044 |
| 10 | 1.891 |
| 15 | 1.914 |
| 20 | 1.831 |
| 25 | 1.816 |
| 30 | 1.888 |
| 35 | 1.841 |
| 40 | 1.796 |
| 45 | 1.778 |
| 50 | 1.763 |
| 55 | 1.778 |
| 60 | 1.761 |
| 65 | 1.722 |
| 70 | 1.727 |
| 75 | 1.765 |
| 80 | 1.733 |
| 85 | 1.749 |
| 90 | 1.748 |
| 95 | 1.710 |
| 100 | 1.704 |
| 105 | 1.657 |
| 110 | 1.704 |
| 115 | 1.752 |
| 120 | 1.683 |
| 125 | 1.702 |
| 130 | 1.680 |
| 135 | 1.720 |
| 140 | 1.752 |
| 145 | 1.715 |
| 150 | 1.747 |
| 155 | 1.717 |

Trial run (10%, before the splitting fix): 11 steps, 6 min, 1.928 -> 1.879.
