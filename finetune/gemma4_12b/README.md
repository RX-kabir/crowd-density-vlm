# Gemma 4 12B fine-tuned for crowd density (LoRA)

Image in, one word out (Low / Medium / High). Task, data roles and protocol: [`../README.md`](../README.md).

| | |
|---|---|
| `06_train_gemma4_lora.py` | training and scoring script (LoRA rank 16 on the language model, vision tower and projector frozen, bf16, 768x768 images, 3 epochs, lr 1e-4, thinking off). `--adapter` scores a saved adapter without retraining; `--epochs 0` scores the untuned model; the test set is only used with `--final`, once per run folder |
| `make_pod_package.py` | builds the zips uploaded to the GPU pod (code and images) |
| `RUNPOD.md` | how the runs were made on RunPod, with costs and pitfalls |
| `run_results/` | one folder per run (results table, metrics, per-image predictions, training history; no weights). `gemma4_12b_{sub25,full}_s{0,1,2}`: 25% / all of the training images, seeds 0-2. `*_test`: the same saved models scored once on the 1,600 test images. `gemma4_12b_untuned_test`: the untuned model with the same prompt. `logs/`: the pod's console logs |

Test results (1,600 images, each model scored once): 25% of the data **83.2%** (sd 0.5, 3 seeds), all data **83.8%** (sd 0.4, 3 seeds), untuned 74.8%; best prompted model 78.9%. Details and comparisons: [`../comparison/Gemma4_12B_FineTune_Findings.md`](../comparison/Gemma4_12B_FineTune_Findings.md).

The six trained adapters are not in the repository (about 240 MB each). They are kept on the author's PC in `gemma4_adapters/` at the repository root, which git ignores: `gemma4_adapter_{sub25,full}_s{0,1,2}.zip`, each containing `best_adapter/`.
