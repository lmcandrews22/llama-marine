# Step 8 · Chat training (Version B -> C), full run · Dec 10, 2026

GPU: 1x A100 40GB PCIe (Lambda, $1.99/hr; A6000 was out of capacity). 2,069 pairs, 100 held back, 2 passes, 130 steps, batch 32, add-on r=32 (83.9M trainable, 1.03%). Training time 1 min 54 s. Total script 5 min incl. export.

| Step | Pass | loss (practice) | eval_loss (held back) |
|---|---|---|---|
| 5 | 1 | 2.304 | |
| 10 | 1 | 2.167 | |
| 15 | 1 | 2.086 | |
| 20 | 1 | 2.002 | |
| 25 | 1 | 1.972 | |
| 30 | 1 | 2.026 | |
| 32 | 1 | | 1.878 |
| 35 | 1 | 1.972 | |
| 40 | 1 | 1.978 | |
| 45 | 1 | 1.986 | |
| 50 | 1 | 2.008 | |
| 55 | 1 | 2.016 | |
| 60 | 1 | 1.951 | |
| 64 | 1 | | **1.841** (lowest) |
| 65 | 1→2 | 2.042 | |
| 70 | 2 | 1.705 | |
| 75 | 2 | 1.600 | |
| 80 | 2 | 1.637 | |
| 85 | 2 | 1.574 | |
| 90 | 2 | 1.611 | |
| 95 | 2 | 1.609 | |
| 96 | 2 | | 1.880 |
| 100 | 2 | 1.615 | |
| 105 | 2 | 1.591 | |
| 110 | 2 | 1.548 | |
| 115 | 2 | 1.584 | |
| 120 | 2 | 1.575 | |
| 125 | 2 | 1.538 | |
| 128 | 2 | | 1.868 |
| 130 | 2 | 1.549 | 1.868 (final) |

Average train loss 1.817. Trial run (20 steps) before: loss 2.24 -> 2.01, eval 1.952 -> 1.927.

Smell test (after full run):
- What should I check before taking my boat out? -> boat condition, engine, trailer, safety gear, route and aids. Good, stopped cleanly.
- What is a fluke? -> WRONG (invented "first dorsal fin" blade). Fluke = summer flounder.
- Why do boats run aground? -> human error: too fast, not watching the chart, not knowing the area. Good, stopped cleanly (trial run had looped).
