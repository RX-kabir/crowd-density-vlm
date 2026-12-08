#!/usr/bin/env bash
# Helper for the Linux lab PC (2x RTX 3090). Run from anywhere:  bash ~/crowd/finetune/lab_pc.sh <command>
#
#   setup          create the conda env "crowd" and install the libraries (about 10 minutes, ~8 GB of disk)
#   login          log in to Hugging Face (you type the token yourself; it is never stored in these scripts)
#   smoke          2-minute checks of both scripts (ConvNeXt on GPU 0, Gemma 3 on GPU 1; downloads Gemma 3 4B the first time)
#   convnext       full ConvNeXt run on GPU 0 in the background, test set evaluated at the end (the control)
#   gemma-pilot    Gemma 3 4B LoRA on 25% of the training images on GPU 1 in the background (holdout only, no test set)
#   gemma-full     Gemma 3 4B LoRA on all training images on GPU 1 in the background (holdout only, no test set)
#   gemma-final    the same full run + the test set (do this once, after you and your supervisor fixed the settings)
#   gemma-untuned  the untuned Gemma 3 4B with the same fixed prompt, all roles including test (reference)
#   run GPU NAME SCRIPT ARGS...   any other run, in the background (ablations); SCRIPT is relative to finetune/, e.g. gemma3_4b/05_train_gemma3_lora.py
#   status         last lines of every log + GPU use
#   pack           zip the small result files (no model weights) into ~/crowd/finetune_results.zip
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="${DATA:-$HOME/crowd/JHU-CROWD++}"
RUNS="$HERE/runs"; mkdir -p "$RUNS"

activate() { source "$(conda info --base)/etc/profile.d/conda.sh"; conda activate crowd; export HF_HUB_DISABLE_PROGRESS_BARS=0 TOKENIZERS_PARALLELISM=false; }

bg() {  # bg GPU NAME SCRIPT ARGS...  -> nohup run, log in runs/NAME.log
  local gpu="$1" name="$2" script="$3"; shift 3
  activate
  echo "starting $name on GPU $gpu; log: $RUNS/$name.log   (safe to close AnyDesk; check with: bash $HERE/lab_pc.sh status)"
  CUDA_VISIBLE_DEVICES="$gpu" nohup python "$HERE/$script" --data-root "$DATA" --out "$RUNS/$name" "$@" > "$RUNS/$name.log" 2>&1 &
  echo "pid $!"
}

case "${1:-help}" in
  setup)
    avail=$(df -BG --output=avail "$HOME" | tail -1 | tr -dc 0-9)
    echo "free disk in home: ${avail} GB (need about 20 GB: libraries 8, Gemma 3 weights 9, images 3)"
    [ "$avail" -lt 20 ] && echo "WARNING: less than 20 GB free. Free some space first (delete ~/Downloads/JHU_images.zip after unzipping) or tell me." || true
    source "$(conda info --base)/etc/profile.d/conda.sh"
    conda create -y -n crowd python=3.11
    conda activate crowd
    pip install --no-cache-dir torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cu124
    pip install --no-cache-dir transformers==5.26.0 peft==0.22.0 accelerate==1.16.0 timm==1.0.31 scipy scikit-learn pandas pillow huggingface_hub
    python - <<'PY'
import torch, transformers, peft, timm
print("torch", torch.__version__, "cuda", torch.cuda.is_available(), "gpus", torch.cuda.device_count(), [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())])
print("transformers", transformers.__version__, "peft", peft.__version__, "timm", timm.__version__)
PY
    echo "setup finished. Next: bash $HERE/lab_pc.sh login" ;;
  login)
    activate
    (hf auth login || huggingface-cli login) ;;
  smoke)
    activate
    echo "== ConvNeXt smoke test (GPU 0)"; CUDA_VISIBLE_DEVICES=0 python "$HERE/convnext/04_train_convnext.py" --smoke --data-root "$DATA" --out "$RUNS/smoke_convnext" 2>&1 | tail -15
    echo "== Gemma 3 smoke test (GPU 1; the first run downloads about 9 GB)"; CUDA_VISIBLE_DEVICES=1 python "$HERE/gemma3_4b/05_train_gemma3_lora.py" --smoke --data-root "$DATA" --out "$RUNS/smoke_gemma" 2>&1 | tail -25
    echo "smoke tests finished. If both end with 'done', continue; otherwise send me the output above." ;;
  convnext)      bg 0 convnext_tiny_s0 convnext/04_train_convnext.py --final ;;
  gemma-pilot)   bg 1 gemma3_4b_sub25_s0 gemma3_4b/05_train_gemma3_lora.py --subset 25 ;;
  gemma-full)    bg 1 gemma3_4b_full_s0 gemma3_4b/05_train_gemma3_lora.py ;;
  gemma-final)   bg 1 gemma3_4b_final_s0 gemma3_4b/05_train_gemma3_lora.py --final ;;
  gemma-untuned) bg 1 gemma3_4b_untuned gemma3_4b/05_train_gemma3_lora.py --epochs 0 --final ;;
  run)           gpu="$2"; name="$3"; script="$4"; shift 4; bg "$gpu" "$name" "$script" "$@" ;;
  status)
    for f in "$RUNS"/*.log; do [ -e "$f" ] && { echo "=== $(basename "$f")"; tail -4 "$f"; }; done
    nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv ;;
  pack)
    cd "$RUNS"/.. && zip -r -q "$HOME/crowd/finetune_results.zip" runs -x "*.pt" "*.safetensors" "*.bin" "*smoke*" && ls -la "$HOME/crowd/finetune_results.zip" ;;
  *) sed -n 2,17p "${BASH_SOURCE[0]}" ;;
esac
