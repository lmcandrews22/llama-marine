# Rules for drafting the practice Q&A (step 8, chat training)

Input: one file in `data/chat-training/passages/batch_NN.jsonl`. Each line has `pid`, `source_file`, `n_questions`, `passage`.
Output: `data/chat-training/drafts/batch_NN.jsonl`, one JSON object per line:

```
{"id": "B03-017-1", "pid": "B03-017", "q": "...", "a": "...", "source": "...", "quote": "..."}
```

For each passage, write `n_questions` Q&A pairs (ids end -1, -2, ...).

## The rules
1. **Only facts from the passage.** Every fact in the answer must be in the passage. Do not add facts from memory.
2. **`quote`** = the exact words copied from the passage that support the answer (one or two sentences).
3. **`source`** = short plain label, e.g. "Navigation Rules, Rule 9", "Coast Guard boater's guide", "Coast Guard seamanship manual", "NOAA Fisheries, bluefish page", "Coast Pilot, Chesapeake Bay", "NTSB report, Emmy Rose".
4. **Questions sound like a real boater or angler asking**: plain, short, sometimes first person ("I'm…", "Can I…"). Mix styles: what / why / how / should I.
5. **Answers are plain English**, 1–4 sentences, answer the question directly first, then stop. Explain jargon in a few words when used. No "According to the passage". No bullet lists.
6. **Skip junk.** If a passage is mostly tables, page numbers, legal boilerplate, coordinates or garble, write nothing for it (or fewer pairs). Better fewer good pairs than filler.
7. **Exact numbers**: keep them exactly as in the passage. Never round or guess.
8. **Rules that vary by state or change yearly** (bag limits, size limits, seasons, speed limits): answer with what the passage says, then add "check your state's current rules" style advice. Never invent a number.
9. **Avoid the 60 test topics.** Do not write about: sternlights/sidelights/anchor lights, horn signals (prolonged/short blasts, danger signal, fog signals), head-on/crossing/overtaking, powerboat vs sailboat right of way, life jacket requirements, registration numbers/decals, fire extinguishers, VHF channel 16, MAYDAY/PAN-PAN, man overboard, cleats, Casco Bay Bridge, Upper Hell Gate, Golden Gate, Columbia River bar, breaking waves over shoals, Vineyard/Nantucket Sounds, Lisianski Inlet, Fleming Key Cut, seiches, El Faro, Conception, Branson duck boat, Golden Ray, Scandies Rose, SEACOR Power, Dali/Key Bridge, Susan K/Natchez bridge, Jig Strike, commercial fishing death rates, Atlantic cod, Jonah crab, right whales, striped bass, lobster claws, Atlantic salmon, haddock, killer whales, Atlantic sturgeon, Maine rules (mooring colors, dive flags, headway speed, buoys, lake speeds), chart abbreviations.
10. **Accident questions**: ask what happened / why / what investigators recommended — use the vessel name if the passage gives it.
