# Gemma 3 4B fine-tuned for crowd density (LoRA)

Image in, one word out (Low / Medium / High). Task, data roles and protocol: [`../README.md`](../README.md).

| | |
|---|---|
| `05_train_gemma3_lora.py` | training and scoring script (LoRA rank 16 on the language model, vision tower frozen, bf16, 896x896 images, 3 epochs, lr 1e-4; the three label words are scored from the next-token log-probabilities). `--adapter` scores a saved adapter without retraining; the test set is only used with `--final`, once per run folder |
| `run_results/` | one folder per run (results table, per-image predictions, training history, log; no weights). `gemma3_4b_{sub25,full}_s{0,1,2}`: 25% / all of the training images, seeds 0-2. `*_test`: the same saved models scored once on the 1,600 test images. `gemma3_4b_untuned_test`: the untuned model with the same prompt. `gemma3_4b_sub25_s0` exists once more as an interrupted first attempt on the lab PC and is not included |

Test results (1,600 images, each model scored once): 25% of the data **81.5%** (sd 2.0, 3 seeds), all data **82.5%** (sd 1.5, 3 seeds), untuned 71.1%; best prompted model 78.9%. Details, the comparison with the ConvNeXt control and the prompted models: [`../comparison/Test_Results.md`](../comparison/Test_Results.md). Validation-stage findings: [`../comparison/Gemma3_4B_FineTune_Findings.md`](../comparison/Gemma3_4B_FineTune_Findings.md).

The trained adapters are not in the repository; they are on the lab PC at `~/crowd/finetune/runs/<run>/best_adapter`.

Run on the lab PC with `bash ~/crowd/finetune/lab_pc.sh run <gpu> <name> gemma3_4b/05_train_gemma3_lora.py --micro-bs 2 --accum 8 --eval-bs 2` (see [`../LAB_PC.md`](../LAB_PC.md)).
