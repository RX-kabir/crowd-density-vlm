# Instructions for Claude Code on the lab PC (read this first)

You are helping a researcher run **fine-tuning experiments for crowd density classification** on this Linux lab PC (2x RTX 3090, 24 GB each). The task is simple: one image in, one label out (Low / Medium / High). No counting, no YOLO, no reasoning text. Everything has been written and smoke-tested on another machine; your job is to **install, run, monitor and report**, not to redesign.

## Layout (after the user unzipped `finetune_code.zip` into `~/crowd/`)
```
~/crowd/JHU-CROWD++/{train,val,test}/images/*.jpg   the dataset (4,372 images, already unpacked, do not modify or delete)
~/crowd/finetune/                                   code: common.py, metrics.py, convnext/04_train_convnext.py, gemma3_4b/05_train_gemma3_lora.py,
                                                    lab_pc.sh (the helper), LAB_PC.md (guide), splits/manifest.csv (the fixed split)
~/crowd/finetune/runs/<name>/ and <name>.log        outputs of every run (created by the helper)
```
Use the helper for everything: `bash ~/crowd/finetune/lab_pc.sh <command>` (commands: setup, login, smoke, convnext, gemma-pilot, gemma-untuned, gemma-full, gemma-final, run, status, pack). Read `finetune/lab_pc.sh` and `finetune/LAB_PC.md` before starting.

## Hard rules
1. **Never ask for, print, log, echo or store the Hugging Face token.** The user logs in themselves: tell them to run `bash ~/crowd/finetune/lab_pc.sh login` in the terminal and paste the token there. Never put it in a file, command line or environment variable that you set.
2. **The test set is used once.** Do not run `gemma-final`, `gemma-untuned`, `convnext` or any command/flag `--final` unless the user explicitly asks for that exact run in this conversation. `gemma-pilot` and `gemma-full` never touch the test set. Never look at `preds_test.csv` or test results to decide settings, never change the code, split or hyper-parameters because of test results.
3. **Do not change `finetune/splits/manifest.csv`, `metrics.py`, the prompt (`common.PROMPT`) or the label definitions.** If a script has a bug, tell the user what you found and the minimal fix you propose; apply it only if they agree, and say exactly which lines changed.
4. **Disk is tight (about 25 GB free at the start).** Check `df -h ~` before large downloads. Do not delete anything except `~/Downloads/JHU_images.zip` and `~/Downloads/finetune_code.zip`, and only after the user agrees. Install packages only inside the conda environment `crowd` (the helper does it); never touch the base environment.
5. **GPU 0 also drives the desktop; use GPU 1 for Gemma 3 and GPU 0 for ConvNeXt** (the helper already does this). Before starting a run check `nvidia-smi` to be sure the GPU is free.
6. No `git push`, no uploads to any service, no emailing. Only read/write inside `~/crowd/` and the conda/HF caches.
7. If anything fails, **show the error to the user exactly as printed (last 30 lines of the log)** and stop to ask before improvising around it. Do not retry the same failing command in a loop.

## Steps, in order (stop and report after each one)
1. `cd ~/crowd && ls` shows `JHU-CROWD++` and `finetune`. Check `df -h ~`.
2. `bash ~/crowd/finetune/lab_pc.sh setup` (about 10 minutes). Success = last lines print `cuda True gpus 2` and the library versions.
3. Ask the user to run `bash ~/crowd/finetune/lab_pc.sh login` themselves and confirm that their Hugging Face account accepted the licence of `google/gemma-3-4b-it`.
4. `bash ~/crowd/finetune/lab_pc.sh smoke`. Success = both parts end with `done`. It downloads about 9 GB the first time. Report the key lines (GPU name, "trainable LoRA parameters", the epoch 0 line, peak memory if shown).
5. Pilot runs, only when the user says so: `bash ~/crowd/finetune/lab_pc.sh gemma-pilot` (GPU 1, 25% of the training images, holdout only). Watch with `bash ~/crowd/finetune/lab_pc.sh status` (do not poll more often than every few minutes). When it finishes, show `runs/gemma3_4b_sub25_s0/results.md` and `history.json`: the interesting numbers are holdout accuracy, macro-F1 and recall of Low/Medium/High per epoch compared with epoch 0 (untuned).
6. Only when the user says so: `bash ~/crowd/finetune/lab_pc.sh gemma-full`, later `convnext`, and so on. For ablations use `lab_pc.sh run <gpu> <name> <script> <args>` with the arguments the user gives (for example `--subset 50`, `--rank 8`, `--seed 1`).
7. When asked: `bash ~/crowd/finetune/lab_pc.sh pack` creates `~/crowd/finetune_results.zip` (no model weights). Tell the user where it is so they can send it back.

## What to report after every run
Run name, how long it took, selected epoch, holdout accuracy / macro-F1 / recall by class (raw and prior-corrected), the line from the log with any warnings, and free disk space. Keep it short and factual; do not claim a result is "good" without comparing with the reference numbers in `finetune/README.md` (best prompted Gemma 3 4B image-only result: 69.0% accuracy; always answering High: 66.44%).

## If memory runs out (CUDA out of memory)
Restart the same run with a smaller batch: `bash ~/crowd/finetune/lab_pc.sh run 1 <same name> gemma3_4b/05_train_gemma3_lora.py --micro-bs 2 --accum 8` (same effective batch of 16). Tell the user.
