"""Phase 3: fine-tune Gemma 4 12B (LoRA, bf16) to answer the crowd density of an image with one word: Low, Medium or High.

Same protocol as the Gemma 3 4B script (finetune/gemma3_4b/05_train_gemma3_lora.py): train on `fit`, choose the epoch on
`holdout_val`, prior correction fitted on `holdout_val`, `official_val` as a second check, the test set only with --final.
The model is scored, not asked to generate: after the prompt it reads the next-token scores of the three label words.

What differs from Gemma 3: the chat template (turns end with <turn|>; with thinking off the template already contains an empty
thought block, so the next token is the answer), images are read at a variable resolution with a budget of 280 soft tokens (the
same budget as the prompted Gemma 4 runs; images are squashed to --size x --size first), attention is sdpa, and the script logs
speed, GPU memory and the estimated cost so that a paid GPU is never run blind.

  python finetune/gemma4_12b/06_train_gemma4_lora.py --smoke                  # a few images, 1 epoch: does everything run, how fast
  python finetune/gemma4_12b/06_train_gemma4_lora.py --subset 25 --seed 0 --out finetune/runs/gemma4_12b_sub25_s0
  python finetune/gemma4_12b/06_train_gemma4_lora.py --adapter finetune/runs/gemma4_12b_sub25_s0/best_adapter --final \\
         --out finetune/runs/gemma4_12b_sub25_s0_test                          # score a saved adapter once on the test set
"""
import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # finetune/ (common.py, metrics.py)
import common as C  # noqa: E402
import metrics as M  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data-root", default=os.path.expanduser("~/crowd/JHU-CROWD++"))
ap.add_argument("--model-id", default="google/gemma-4-12B-it")
ap.add_argument("--out", default=str(C.HERE / "runs" / "gemma4_12b_s0"))
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--micro-bs", type=int, default=4)
ap.add_argument("--accum", type=int, default=4, help="gradient accumulation steps (effective batch = micro-bs x accum)")
ap.add_argument("--eval-bs", type=int, default=8)
ap.add_argument("--lr", type=float, default=1e-4)
ap.add_argument("--rank", type=int, default=16)
ap.add_argument("--subset", type=int, default=100, choices=[25, 50, 100])
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--size", type=int, default=768, help="images are squashed to size x size first; 768 gives about 256 soft tokens (budget 280)")
ap.add_argument("--usd-per-hour", type=float, default=1.09, help="only used to print the estimated cost")
ap.add_argument("--max-minutes", type=float, default=0, help="stop starting new epochs after this many minutes of training (0 = no limit)")
ap.add_argument("--smoke", action="store_true")
ap.add_argument("--cpu-test", action="store_true", help="only for checking the code on a laptop with a tiny random model; never for real runs")
ap.add_argument("--final", action="store_true", help="also evaluate on the 1,600 test images (once per run folder)")
ap.add_argument("--allow-repeat", action="store_true")
ap.add_argument("--adapter", default=None, help="a saved best_adapter folder: no training, only scores it on every role "
                                                "(with --final also on the test set). Use a NEW --out folder.")
a = ap.parse_args()

out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
marker = C.final_guard(out, a.final, a.allow_repeat)
if a.adapter:
    assert Path(a.adapter, "adapter_model.safetensors").exists() or Path(a.adapter, "adapter_model.bin").exists(), f"no adapter weights in {a.adapter}"
if a.smoke:
    a.epochs, a.micro_bs, a.accum, a.eval_bs = 1, 2, 2, 3
if a.adapter:
    a.epochs = 0   # scoring only, no training (also with --smoke)
random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
dev = "cpu" if a.cpu_test else "cuda"
assert a.cpu_test or torch.cuda.is_available(), "no GPU visible"
GPU = torch.cuda.is_available() and not a.cpu_test


def gib(x):
    return x / 2**30


C.log(f"{torch.cuda.get_device_name(0) if GPU else 'CPU (test only)'}, model {a.model_id}, run folder {out}")

from peft import LoraConfig, get_peft_model  # noqa: E402
from transformers import AutoModelForImageTextToText, AutoProcessor, get_cosine_schedule_with_warmup  # noqa: E402

man = C.load_manifest(a.data_root, with_test=a.final)
rows = C.select_rows(man, a.subset, final=a.final, smoke=a.smoke, seed=a.seed)
C.log({k: len(v) for k, v in rows.items()})
imgs = {k: C.load_images(v.path.tolist(), a.size) for k, v in rows.items()}

processor = AutoProcessor.from_pretrained(a.model_id)
tok = processor.tokenizer
tok.padding_side = "left"
msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": C.PROMPT}]}]
PROMPT_TEXT = processor.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False, enable_thinking=False)
END = "<turn|>"   # end of the model turn in the Gemma 4 chat template
assert PROMPT_TEXT.rstrip().endswith("<channel|>"), "unexpected chat template: with thinking off the prompt should end with an empty thought block"
C.log("prompt text:", repr(PROMPT_TEXT))
LABEL_WORDS = [C.LABELS[0], C.LABELS[1], C.LABELS[2]]
FIRST_IDS = [tok(w, add_special_tokens=False).input_ids[0] for w in LABEL_WORDS]
assert len(set(FIRST_IDS)) == 3, f"the first tokens of the label words are not distinct: {FIRST_IDS}"
ANS_IDS = {k: tok(C.LABELS[k] + END, add_special_tokens=False).input_ids for k in (0, 1, 2)}
C.log("label first-token ids", dict(zip(LABEL_WORDS, FIRST_IDS)), "| answer token ids", ANS_IDS)

model = AutoModelForImageTextToText.from_pretrained(a.model_id, dtype=torch.bfloat16, attn_implementation="sdpa", device_map={"": 0} if GPU else None)
C.log("model class", type(model).__name__, "| GPU memory after loading", f"{gib(torch.cuda.memory_allocated()):.1f} GiB" if GPU else "n/a")
model.config.use_cache = False
for p in model.parameters():
    p.requires_grad_(False)
lcfg = LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05, bias="none",
                  target_modules=r".*language_model.*\.(q_proj|k_proj|v_proj|o_proj|gate_proj|up_proj|down_proj)")
if a.adapter:   # score a saved adapter, no training
    from peft import PeftModel  # noqa: E402
    model = PeftModel.from_pretrained(model, a.adapter, is_trainable=False)
    C.log(f"loaded adapter {a.adapter} (no training in this run)")
else:
    model = get_peft_model(model, lcfg)
    n_tr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    C.log(f"trainable LoRA parameters: {n_tr / 1e6:.1f} M (rank {a.rank}, language model only; vision tower and projector frozen)")
    assert n_tr > 0
if a.epochs > 0:
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()


def encode(idx_arr, texts):
    pil = [[Image.fromarray(x)] for x in idx_arr]
    enc = processor(text=texts, images=pil, return_tensors="pt", padding=True)
    enc = {k: v.to(dev) for k, v in enc.items()}
    if "pixel_values" in enc:
        enc["pixel_values"] = enc["pixel_values"].to(torch.bfloat16)
    return enc


MASS = []   # probability the model puts on the three label words (a healthy value is close to 1)
T0 = time.time()


@torch.no_grad()
def score(role):
    """(n, 3) log-probabilities over the three label words, from the next-token scores after the prompt."""
    model.eval()
    n, res = len(rows[role]), []
    for i in range(0, n, a.eval_bs):
        enc = encode(imgs[role][i:i + a.eval_bs], [PROMPT_TEXT] * len(imgs[role][i:i + a.eval_bs]))
        with torch.autocast(dev, dtype=torch.bfloat16):
            lg = model(**enc, use_cache=False).logits[:, -1, :].float()
        MASS.append(torch.softmax(lg, dim=-1)[:, FIRST_IDS].sum(-1).mean().item())
        res.append(torch.log_softmax(lg[:, FIRST_IDS], dim=-1).cpu())
    return torch.cat(res).numpy()


def holdout_eval(tag):
    lp = score("holdout_val")
    r = M.evaluate(rows["holdout_val"].crowd_density.values, lp.argmax(1))
    C.log(f"[{tag}] label-word probability mass {np.mean(MASS[-(len(lp) // a.eval_bs + 1):]):.3f} | holdout acc {r['accuracy']:.1f} macro-F1 {r['f1_macro']:.1f} recall L/M/H "
          f"{r['recall_Low']:.0f}/{r['recall_Medium']:.0f}/{r['recall_High']:.0f}, predicted High {r['predicted_High_pct']:.0f}%")
    return r


hist = [dict(epoch=0, **{k: v for k, v in holdout_eval("epoch 0, " + ("loaded adapter" if a.adapter else "untuned")).items() if k in ("accuracy", "f1_macro", "balanced_accuracy")})]
best, best_ep, best_state = hist[0]["f1_macro"], 0, None

trainable = [p for p in model.parameters() if p.requires_grad]
n_fit = len(rows["fit"])
steps_per_epoch = max(1, (n_fit // a.micro_bs) // a.accum)
if trainable:
    opt = torch.optim.AdamW(trainable, lr=a.lr, weight_decay=0.0)
    sched = get_cosine_schedule_with_warmup(opt, int(0.06 * steps_per_epoch * a.epochs), max(1, steps_per_epoch * a.epochs))
labels_fit = rows["fit"].crowd_density.values

for ep in range(1, a.epochs + 1):
    model.train()
    t_ep = time.time()
    order = np.random.default_rng(a.seed * 1000 + ep).permutation(n_fit)
    tot, cnt, step = 0.0, 0, 0
    for b in range(0, (n_fit // a.micro_bs) * a.micro_bs, a.micro_bs):
        idx = np.sort(order[b:b + a.micro_bs])
        texts = [PROMPT_TEXT + C.LABELS[labels_fit[j]] + END for j in idx]
        enc = encode(imgs["fit"][idx], texts)
        lab = torch.full_like(enc["input_ids"], -100)
        for r_i, j in enumerate(idx):          # left padding: the answer is the last k tokens of every row
            ids = ANS_IDS[labels_fit[j]]
            k = len(ids)
            assert enc["input_ids"][r_i, -k:].tolist() == ids, "answer tokens do not sit at the end of the sequence as expected"
            lab[r_i, -k:] = enc["input_ids"][r_i, -k:]
        with torch.autocast(dev, dtype=torch.bfloat16):
            loss = model(**enc, labels=lab, use_cache=False).loss
        (loss / a.accum).backward()
        tot += loss.item(); cnt += 1
        if cnt % a.accum == 0:
            torch.nn.utils.clip_grad_norm_(trainable, 1.0)
            opt.step(); sched.step(); opt.zero_grad(set_to_none=True); step += 1
            if step % 10 == 0 or step == 1:
                el = (time.time() - T0) / 60
                C.log(f"epoch {ep} step {step}/{steps_per_epoch} loss {tot / cnt:.4f} | {el:.1f} min, peak GPU {gib(torch.cuda.max_memory_allocated()) if GPU else 0:.1f} GiB, "
                      f"cost so far about ${el / 60 * a.usd_per_hour:.2f}")
    if cnt % a.accum:      # leftover micro-batches at the end of the epoch
        torch.nn.utils.clip_grad_norm_(trainable, 1.0); opt.step(); sched.step(); opt.zero_grad(set_to_none=True)
    r = holdout_eval(f"epoch {ep}/{a.epochs}, train loss {tot / max(cnt, 1):.4f}")
    hist.append({"epoch": ep, "train_loss": tot / max(cnt, 1), "accuracy": r["accuracy"], "f1_macro": r["f1_macro"],
                 "balanced_accuracy": r["balanced_accuracy"]})
    if r["f1_macro"] > best:   # epoch selection on holdout_val only
        best, best_ep = r["f1_macro"], ep
        best_state = {n: p.detach().cpu().clone() for n, p in model.named_parameters() if p.requires_grad}
        model.save_pretrained(out / "best_adapter")
    if GPU:
        torch.cuda.empty_cache()
    C.log(f"epoch {ep} training took {(time.time() - t_ep) / 60:.1f} min = {(time.time() - t_ep) / max(cnt * a.micro_bs, 1):.2f} s per training image (includes the holdout scoring below)")
    C.log(f"after epoch {ep}: {(time.time() - T0) / 60:.1f} min, about ${(time.time() - T0) / 3600 * a.usd_per_hour:.2f}")
    if a.max_minutes and (time.time() - T0) / 60 > a.max_minutes and ep < a.epochs:
        C.log(f"--max-minutes {a.max_minutes} reached: stopping after epoch {ep}")
        break

json.dump(hist, open(out / "history.json", "w"), indent=1)
if best_state is not None:
    with torch.no_grad():
        for n, p in model.named_parameters():
            if n in best_state:
                p.copy_(best_state[n].to(p.device, p.dtype))
if a.adapter:
    C.log(f"scoring the saved adapter {a.adapter} (holdout macro-F1 {best:.1f} must match the run that saved it)")
else:
    C.log(f"selected epoch {best_ep} (holdout macro-F1 {best:.1f})" + (" = the untuned model" if best_ep == 0 else ""))

lps = {role: score(role) for role in rows if role != "fit"}
tag = (f"gemma4-12b LoRA adapter {Path(a.adapter).parent.name}" if a.adapter else
       f"gemma4-12b LoRA r{a.rank} subset{a.subset} seed{a.seed} epochs{a.epochs}") + (" SMOKE" if a.smoke else "")
C.report(out, lps, rows, tag, extra={"selected_epoch": "loaded adapter" if a.adapter else best_ep, "adapter": a.adapter,
                                     "train_images": "none (adapter scored)" if a.adapter else n_fit, "lr": a.lr,
                                     "effective_batch": a.micro_bs * a.accum, "test_evaluated": a.final})
if a.final and not a.smoke:
    marker.write_text("test set evaluated\n")
C.log(f"done in {(time.time() - T0) / 60:.1f} min, estimated cost about ${(time.time() - T0) / 3600 * a.usd_per_hour:.2f} at ${a.usd_per_hour}/h; peak GPU memory {gib(torch.cuda.max_memory_allocated()) if GPU else 0:.1f} GiB")
