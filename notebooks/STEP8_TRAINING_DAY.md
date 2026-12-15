# Step 8 training day: checklist

Nothing here has been run yet. Rent the GPU only when you're ready.

## Upload these 5 files to Lambda (drag them next to each other)
1. `notebooks/step8_chat_training.ipynb`
2. `notebooks/train_chat.py`
3. `data/chat-training/chat_train.jsonl`
4. `data/chat-training/chat_holdout.jsonl`
5. `backups/version-B-pretrained-addon.zip` (2.7 GB)

**Heads up:** the 2.7 GB add-on goes up through the browser like last time. Depending on your internet that's about 10–20 minutes of GPU time (about $0.30). Start that upload first, and upload the small files while it goes.

## Run it
- Same machine as last time: **1x A6000**, image **Lambda Stack 24.04**, no filesystem.
- Open the notebook → **Run → Run All Cells**. **No kernel switching this time.** It runs inside the clean workspace by itself.
- Part 1 builds the clean workspace (~5 min). Part 2 unpacks the add-on. Part 3 trains.
- `TRIAL_RUN = True` first: 20 steps (~5 min after setup). Check that `loss` and `eval_loss` go down and the 3 test answers look sane.
- Then set `TRIAL_RUN = False` and run **only part 3** again: 2 passes, about 130 steps, ~10–15 min, plus ~15 min to export.
  - The first run also rebuilds Version B (about 5 min). The real run skips that, because it's already done.

## What to watch
- `loss`: practice pairs. It should go down.
- `eval_loss`: the 100 held-back pairs. It should go down too. If it starts going **up** in pass 2, that means it's memorizing. Tell me.

## Download, then terminate
1. In the `marine-C-chat-trained-gguf_gguf` folder → right-click the `.gguf` → **Download** (~5 GB).
2. New cell: `!zip -r chat-addon.zip marine-C-chat-trained-addon` → right-click → **Download**.
3. When both finish: Lambda dashboard → **Terminate**.

## Back on the Mac
- Move the `.gguf` to `ollama/` and rename it to `version-C-chat-trained.gguf`.
- `ollama create marine-C-chat-trained -f Modelfile.version-C-chat-trained` (run from `ollama/`).
- Test on the 60 real questions **only when you say go**.

Expected cost: about $1–1.50.
