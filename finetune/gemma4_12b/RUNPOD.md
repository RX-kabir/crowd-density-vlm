# Gemma 4 12B fine-tuning on RunPod (budget: about $12)

Code: `06_train_gemma4_lora.py` (same protocol as the Gemma 3 4B runs). Upload packages: `make_pod_package.py` -> `gemma4_pod.zip` (code + 2,772 training / validation images, about 520 MB) and, only for the final scoring, `gemma4_pod_test_images.zip` (1,600 test images, about 300 MB).

**GPU.** A 48 GB card is enough (24 GB of weights in bf16 + a small LoRA): A40 (about $0.59/h) or L40S / RTX 6000 Ada (about $1.09/h). Template: a PyTorch one (torch 2.x, CUDA 12). Container disk 40 GB, volume disk 40 GB. The model repo `google/gemma-4-12B-it` can be listed without a token; if the download asks for one, the person running the pod logs in themselves (`hf auth login`); a token is never pasted anywhere else.

**Stage 1: smoke test (about 20 minutes, under $0.50).**
```bash
cd /workspace && unzip -q gemma4_pod.zip && cd crowd
pip install -q transformers==5.26.0 peft==0.22.0 accelerate==1.16.0 scipy scikit-learn pandas pillow
nvidia-smi --query-gpu=name,memory.total --format=csv; python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
pip uninstall -y kernels        # the pod image ships it; it tries to fetch a hub kernel and fails with a trust error
python finetune/gemma4_12b/06_train_gemma4_lora.py --smoke --data-root /workspace/crowd/JHU-CROWD++ --out /workspace/runs/smoke --usd-per-hour 0.59
```
Pod notes from the first real run: download the model once (`snapshot_download("google/gemma-4-12B-it")`, about 5 minutes), then run with `HF_HUB_OFFLINE=1` (anonymous requests were rate limited, HTTP 429, and the script waited 108 s). The browser upload of the 517 MB zip ran at only about 0.6 MB/s (about 14 minutes, about $0.14), so start the pod and the upload together and chain the commands to start as soon as the zip is complete.
Read from the log: the "label-word probability mass" of the untuned model (should be close to 1; if it is near 0 the prompt format is wrong, stop), peak GPU memory, seconds per training image, the estimated cost. Then **terminate** the pod (Stop still bills for disk).

**Stage 2: one run on 25% of the training images, 3 epochs (expected 30-60 minutes).**
```bash
python finetune/gemma4_12b/06_train_gemma4_lora.py --subset 25 --seed 0 --micro-bs 4 --accum 4 --eval-bs 8 --out /workspace/runs/gemma4_12b_sub25_s0 --usd-per-hour 0.59 --max-minutes 90
```
The adapter is saved in `/workspace/runs/gemma4_12b_sub25_s0/best_adapter` (copy it and the small result files out before terminating the pod).

**Stage 3: score the saved adapter once on the test set** (unzip `gemma4_pod_test_images.zip` into `/workspace` first):
```bash
python finetune/gemma4_12b/06_train_gemma4_lora.py --adapter /workspace/runs/gemma4_12b_sub25_s0/best_adapter --final --out /workspace/runs/gemma4_12b_sub25_s0_test --usd-per-hour 0.59
```
One test scoring per saved model (the script refuses a second one in the same folder). Do not look at test numbers before the epoch and the configuration are fixed on holdout / official val.

## What the real runs did (A40, one day, about $3.7)

**Getting the data onto the pod.** The browser upload was too slow. What worked: put `JHU_images.zip` on Google Drive, share it by link, download it on the pod with `gdown` (about 70 MB/s), then set the link back to restricted. Compare `md5sum` of the code files and `manifest.csv` with the local copies before training. With all images on the pod, the test-images zip is not needed.

**Running unattended.** Chain the runs in one background shell that logs to a file, using `--data-root /workspace/data/JHU-CROWD++`:

```bash
( trap '' HUP; cd /workspace/crowd && export HF_HUB_OFFLINE=1
  for s in 0 1 2; do
    R=/workspace/runs/gemma4_12b_full_s$s
    python finetune/gemma4_12b/06_train_gemma4_lora.py --subset 100 --seed $s --micro-bs 4 --accum 4 --eval-bs 8 --data-root /workspace/data/JHU-CROWD++ --usd-per-hour 0.59 --out $R
    python finetune/gemma4_12b/06_train_gemma4_lora.py --adapter $R/best_adapter --final --eval-bs 8 --data-root /workspace/data/JHU-CROWD++ --usd-per-hour 0.59 --out ${R}_test
  done ) > /workspace/run.log 2>&1 &
```

Untuned reference: `--epochs 0 --final` (no `--adapter`).

**Safety timer.** Start a second background shell that deletes the pod after a set time (`sleep 23400; runpodctl remove pod $RUNPOD_POD_ID`), so a forgotten pod cannot drain the balance. To change it, stop the parent shell before its `sleep`; killing only the `sleep` deletes the pod at once.

**Getting results off the pod.** Zip the run folders (`bsdtar -a -cf results.zip --exclude '*best_adapter*' runs`) and each `best_adapter`, note their `md5sum`, download in an ordinary browser through Jupyter's file links, and compare the checksums. The desktop app's built-in browser could not download files.

**Measured.** Peak GPU memory 27.7 GiB training and 24.9 GiB scoring; 25% run: 24 min training + 11 min test scoring; all-data run: 64 min + 8 to 11 min.
