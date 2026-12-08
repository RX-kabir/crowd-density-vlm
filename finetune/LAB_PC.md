# Running the fine-tuning on the lab PC (Linux, 2x RTX 3090), step by step

Everything is started with one helper: `bash ~/crowd/finetune/lab_pc.sh <command>`. Runs go to the background and write a log, so closing AnyDesk does not stop them.

## One-time preparation
1. **Folder layout.** After unzipping you should have `~/crowd/JHU-CROWD++/{train,val,test}/images` (done) and `~/crowd/finetune/` (this folder).
   ```bash
   cd ~/crowd && unzip -q ~/Downloads/finetune_code.zip && ls
   ```
   Expected: `JHU-CROWD++  finetune`. Then free 3 GB: `rm ~/Downloads/JHU_images.zip` (the images are already unpacked).
2. **Install** (about 10 minutes):
   ```bash
   bash ~/crowd/finetune/lab_pc.sh setup
   ```
   It creates a separate conda environment called `crowd`, so your base environment is not touched. The last lines must show `cuda True gpus 2`.
3. **Hugging Face login** (you type the token yourself, in the terminal only):
   ```bash
   bash ~/crowd/finetune/lab_pc.sh login
   ```
   Your account must have accepted the licence on the page of `google/gemma-3-4b-it`.
4. **Smoke test** (about 5 minutes plus the 9 GB Gemma download the first time):
   ```bash
   bash ~/crowd/finetune/lab_pc.sh smoke
   ```
   Both parts must end with `done`. If not, copy everything printed and send it to me.

## The runs (in this order)
| Command | GPU | What | Time (estimate) |
|---|---|---|---|
| `convnext` | 0 | ConvNeXt control, trained on `fit`, test set evaluated at the end | 30-60 min |
| `gemma-pilot` | 1 | Gemma 3 4B LoRA, 25% of the training images, holdout only | 15-25 min |
| `gemma-untuned` | 1 | untuned Gemma 3 4B, same fixed prompt, all roles | 10 min |
| `gemma-full` | 1 | Gemma 3 4B LoRA, all 1,817 `fit` images, 3 epochs, holdout only | 40-60 min |

The two GPUs are independent, so `convnext` and a Gemma run can go at the same time. Check progress at any time:
```bash
bash ~/crowd/finetune/lab_pc.sh status
```
`gemma-final` (full run plus the test set) is for later, once the settings are fixed. The test set is never touched by `gemma-pilot` or `gemma-full`.

## Bring the results back
```bash
bash ~/crowd/finetune/lab_pc.sh pack
```
Upload `~/crowd/finetune_results.zip` (small; no model weights) to Drive and download it on your laptop.

## If something fails
- `CUDA out of memory` in a Gemma run: restart it with a smaller batch, for example `bash ~/crowd/finetune/lab_pc.sh run 1 gemma3_4b_full_s0 gemma3_4b/05_train_gemma3_lora.py --micro-bs 2 --accum 8`
- `images from the manifest are missing`: the `--data-root` is wrong; it must be the folder that contains `train/`, `val/` and `test/` (default `~/crowd/JHU-CROWD++`).
- A 401/403 error from Hugging Face: login again, and check that the licence of `google/gemma-3-4b-it` is accepted.
- Anything else: send me the last 30 lines of the log (`tail -30 ~/crowd/finetune/runs/<name>.log`).
