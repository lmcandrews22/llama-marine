# Step 8 · Chat training (Version B -> Version C)
# Run from the notebook. It runs inside the clean workspace (~/marine-env),
# so there is no kernel to switch.
#
# Settings come from the notebook:  TRIAL=1 means a short test (20 steps, no export).

import os, json, gc, time

TRIAL       = os.environ.get("TRIAL", "1") == "1"
BASE_MODEL  = "unsloth/Meta-Llama-3.1-8B"   # plain Llama, same as Version A
B_ADDON     = "marine-B-addon"              # yesterday's add-on (from version-B-pretrained-addon.zip)
B_MERGED    = "marine-B-merged"             # Version B with the add-on folded in
TRAIN_FILE  = "chat_train.jsonl"
HOLDOUT     = "chat_holdout.jsonl"
OUT         = "marine-C-chat-trained"

WINDOW      = 512      # longest Q&A pair is ~135 tokens, so 512 is plenty
ADDON_SIZE  = 32       # small add-on: it's learning a habit, not new facts
PASSES      = 2
LEARNING_RATE = 2e-4

# The format every question/answer is shown in. Ollama uses this exact same format later.
PROMPT = "Below is a question from a boater or angler. Answer it clearly and briefly.\n\n### Question:\n{q}\n\n### Answer:\n"

def say(*a): print(*a, flush=True)
t0 = time.time()

# ---------- 1. Rebuild Version B and fold the add-on in (only the first time) ----------
from unsloth import FastLanguageModel
import torch

if not os.path.exists(os.path.join(B_MERGED, "config.json")):
    if not os.path.exists(B_ADDON):
        raise SystemExit(f"Can't find the '{B_ADDON}' folder. Upload version-B-pretrained-addon.zip and run the unzip cell first.")
    say("1/5  Loading plain Llama + yesterday's add-on (Version B)...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=B_ADDON, max_seq_length=WINDOW, load_in_4bit=True)
    say("     Folding the add-on into the model (about 5 minutes)...")
    model.save_pretrained_merged(B_MERGED, tokenizer, save_method="merged_16bit")
    del model; gc.collect(); torch.cuda.empty_cache()
else:
    say("1/5  Version B already rebuilt, skipping.")

# ---------- 2. Load Version B and attach a new small add-on ----------
say("2/5  Loading Version B and attaching the new chat add-on...")
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name=B_MERGED, max_seq_length=WINDOW, load_in_4bit=True)
model = FastLanguageModel.get_peft_model(
    model, r=ADDON_SIZE, lora_alpha=ADDON_SIZE, lora_dropout=0,
    target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
    use_gradient_checkpointing="unsloth", random_state=3407)
model.print_trainable_parameters()

# ---------- 3. Load the Q&A pairs ----------
from datasets import load_dataset
END = tokenizer.eos_token
def fmt(b): return {"text": [PROMPT.format(q=q) + a + END for q, a in zip(b["q"], b["a"])]}
train = load_dataset("json", data_files=TRAIN_FILE, split="train").map(fmt, batched=True)
hold  = load_dataset("json", data_files=HOLDOUT,   split="train").map(fmt, batched=True)
say(f"3/5  Practice pairs: {len(train)} to train on, {len(hold)} held back to check for memorizing")

# ---------- 4. Train ----------
from trl import SFTTrainer, SFTConfig
from unsloth.chat_templates import train_on_responses_only

import inspect
settings = dict(
    dataset_text_field="text", packing=False,
    per_device_train_batch_size=8, gradient_accumulation_steps=4,   # 8 x 4 = 32 pairs per step
    per_device_eval_batch_size=8,
    num_train_epochs=PASSES, max_steps=(20 if TRIAL else -1),
    learning_rate=LEARNING_RATE, warmup_ratio=0.05, lr_scheduler_type="cosine",
    optim="adamw_8bit", weight_decay=0.01, bf16=True,
    logging_steps=5,
    eval_strategy="steps", eval_steps=(10 if TRIAL else 32),     # held-back check ~4 times
    save_strategy="no", output_dir="chat-checkpoints",
    report_to="none", seed=3407)
# The library renamed some settings over time; use whichever name this version has.
cfg_fields = SFTConfig.__dataclass_fields__
settings["max_length" if "max_length" in cfg_fields else "max_seq_length"] = WINDOW
if "completion_only_loss" in cfg_fields: settings["completion_only_loss"] = False  # we mask questions ourselves below
tok_arg = "processing_class" if "processing_class" in inspect.signature(SFTTrainer.__init__).parameters else "tokenizer"

trainer = SFTTrainer(model=model, train_dataset=train, eval_dataset=hold,
                     args=SFTConfig(**settings), **{tok_arg: tokenizer})
# Only score the answer words, not the question (the "look back" part stays visible)
trainer = train_on_responses_only(trainer, instruction_part="### Question:\n", response_part="### Answer:\n")

say("4/5  Training. 'loss' = practice pairs, 'eval_loss' = held-back pairs. Both should go down.")
stats = trainer.train()
say(f"     Done in {stats.metrics['train_runtime']/60:.0f} min. Average loss {stats.metrics['train_loss']:.3f}")

# ---------- 5. Smell test, save ----------
FastLanguageModel.for_inference(model)
smell = ["What should I check before taking my boat out for the day?",
         "What is a fluke?",
         "Why do boats run aground?"]
for q in smell:
    ids = tokenizer(PROMPT.format(q=q), return_tensors="pt").to("cuda")
    out = model.generate(**ids, max_new_tokens=120, do_sample=False)
    ans = tokenizer.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
    say(f"\n• Q: {q}\n  A: {ans.strip()}")

model.save_pretrained(OUT + "-addon"); tokenizer.save_pretrained(OUT + "-addon")
say("\n5/5  Add-on saved.")
if TRIAL:
    say("TRIAL done (no export). If the losses went down and the answers look sane, set TRIAL_RUN = False and run the training cell again.")
else:
    model.save_pretrained_gguf(OUT + "-gguf", tokenizer, quantization_method="q4_k_m")
    say(f"GGUF saved (look in {OUT}-gguf_gguf). Total {(time.time()-t0)/60:.0f} min. Download it, then SHUT THE GPU OFF.")
