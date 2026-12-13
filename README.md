# crowd-density-vlm

**Can vision-language models count a crowd and judge how dense it is — and does a YOLO count, a few labelled examples, or a written definition of "density" help?**

This repository benchmarks vision-language models (VLMs) on two tasks over the **1,600-image JHU-CROWD++ test set**:

1. **Crowd counting** — predict the exact number of people (metrics: MAE, RMSE, MAPE).
2. **Crowd-density classification** — predict Low / Medium / High (0 / 1 / 2) (metrics: accuracy, weighted precision / recall / F1).

Every model is tested under the same six conditions (3 prompting strategies × with / without an auxiliary YOLO count), against a YOLO-only counting baseline. **Fine-tuned Gemma 3 4B and Gemma 4 12B** (LoRA) and a vision-only ConvNeXt control for density classification are in [`finetune/`](finetune/README.md). The experimental work is finished. **Everything we did and found, model by model, is in [docs/ALL_FINDINGS.md](docs/ALL_FINDINGS.md)**; remaining write-up tasks are in [docs/ROADMAP.md](docs/ROADMAP.md).

---

## Experiment matrix

| Prompting strategy | Experiment A (image only) | Experiment B (image + YOLO-predicted count) |
|---|---|---|
| **5-shot** — five labelled support examples, then the test image | ✔ | ✔ |
| **Zero-shot** — no examples; density labels are bare ("0 = Low …") | ✔ | ✔ |
| **Zero-shot + density definition** — no examples; Low / Medium / High defined visually in the prompt | ✔ | ✔ |

| Model | Type | Status |
|---|---|---|
| Qwen2.5-VL-3B | open-source, greedy decoding | all 6 conditions done |
| LLaVA-Interleave-0.5B | open-source, greedy decoding | all 6 conditions done |
| Gemma 3 (4B) | open-source, greedy decoding | all 6 conditions done |
| GPT-6.1 Terra | closed, OpenAI Batch API, medium reasoning effort (non-deterministic) | all 6 conditions done |
| Claude Haiku 5.5 | closed, Anthropic Message Batches API, medium effort (non-deterministic) | notebooks in `claude_haiku/`; all six conditions done (5-shot, zero-shot, zero-shot + density definition, each A and B) |
| Claude Sonnet 5.5 | closed, Anthropic Message Batches API, medium effort (non-deterministic) | notebooks in `claude_sonnet/`; all six conditions done (5-shot, zero-shot, zero-shot + density definition, each A and B) |
| Gemma 4 12B | open weights, bf16 inference with vLLM on a RunPod A100; greedy direct-answer evaluation on all 1,600 images (comparable with the other models; rows in the table below) plus chain-of-thought (2,048-token reasoning budget, sampled decoding, reasoning text saved in the CSV) on a fixed random subset of 400 images, reported separately | notebooks, results and findings in `gemma4/` and `gemma4_runpod/`; all six conditions done in both modes |
| Fine-tuned Gemma 3 4B and Gemma 4 12B (LoRA) and a ConvNeXt control | density classification only (image in, Low / Medium / High out; no counts, no YOLO); trained on 454 or 1,817 images from the official train set, scored once on the 1,600 test images | done. Test accuracy with 25% / all of the training data (three seeds each): Gemma 4 12B 83.2% / 83.8%, Gemma 3 4B 81.5% / 82.5%; ConvNeXt-tiny (all data) 81.9%, best prompted model 78.9% ([`finetune/comparison/Test_Results.md`](finetune/comparison/Test_Results.md)) |

The exact prompt text of each condition is in [`prompts/`](prompts/). Full protocol: [docs/experiment_design.md](docs/experiment_design.md).

---

## Headline results

All numbers are recomputed from the saved CSVs by [`scripts/summarize_results.py`](scripts/summarize_results.py) (table also in [`Final_Comparison/all_conditions_summary.csv`](Final_Comparison/all_conditions_summary.csv)). Lower is better for MAE / RMSE / MAPE; higher is better for density metrics. "Valid counts" is the number of the 1,600 responses with a parseable count.

> **Updated 14 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped, and the Experiment B answers of the four open models (Qwen, LLaVA, Gemma 3, Gemma 4) and of the three closed models (GPT-6.1 Terra, Claude Haiku 5.5, Claude Sonnet 5.5) were re-run for the 133 images whose count changed and merged with the rest.

| Model | Condition | Exp. | MAE | RMSE | MAPE % | Density acc. % | Density F1 % | Valid counts |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 5-shot | A | 404.15 | 1203.67 | 329.41 | 67.50 | 63.25 | 1600 |
| Qwen2.5-VL-3B | 5-shot | B | 243.58 | 868.52 | 131.96 | 58.13 | 58.85 | 1600 |
| Qwen2.5-VL-3B | Zero-shot | A | 725.92 | 2469.95 | 194.24 | 66.75 | 54.85 | 1600 |
| Qwen2.5-VL-3B | Zero-shot | B | 248.52 | 906.20 | 66.58 | 65.81 | 55.71 | 1600 |
| Qwen2.5-VL-3B | Zero-shot + density definition | A | 694.18 | 2692.04 | 174.09 | 68.00 | 58.02 | 1600 |
| Qwen2.5-VL-3B | Zero-shot + density definition | B | 241.81 | 889.40 | 65.16 | 66.69 | 58.40 | 1600 |
| LLaVA-Interleave-0.5B | 5-shot | A | 503.34 | 1184.49 | 1013.03 | 47.96 | 49.51 | 1577 |
| LLaVA-Interleave-0.5B | 5-shot | B | 307.23 | 768.82 | 523.31 | 38.94 | 42.57 | 1597 |
| LLaVA-Interleave-0.5B | Zero-shot | A | 380.67 | 683.61 | 216.31 | 12.71 | 2.90 | 617 |
| LLaVA-Interleave-0.5B | Zero-shot | B | 215.82 | 649.53 | 51.63 | 14.56 | 4.65 | 1599 |
| LLaVA-Interleave-0.5B | Zero-shot + density definition | A | 411.84 | 747.17 | 269.81 | 14.52 | 3.68 | 361 |
| LLaVA-Interleave-0.5B | Zero-shot + density definition | B | 217.02 | 650.52 | 54.05 | 14.21 | 4.02 | 1598 |
| Gemma 3 (4B) | 5-shot | A | 264.87 | 950.48 | 104.21 | 69.00 | 67.15 | 1600 |
| Gemma 3 (4B) | 5-shot | B | 228.92 | 868.59 | 88.51 | 66.56 | 62.34 | 1600 |
| Gemma 3 (4B) | Zero-shot | A | 332.24 | 2687.40 | 61.82 | 64.69 | 63.17 | 1599 |
| Gemma 3 (4B) | Zero-shot | B | 222.54 | 867.36 | 55.78 | 64.62 | 63.23 | 1600 |
| Gemma 3 (4B) | Zero-shot + density definition | A | 326.50 | 2397.06 | 66.12 | 42.50 | 42.85 | 1599 |
| Gemma 3 (4B) | Zero-shot + density definition | B | 232.01 | 910.75 | 57.87 | 37.31 | 36.19 | 1600 |
| GPT-6.1 Terra | 5-shot | A | 140.21 | 599.80 | 50.17 | 77.81 | 77.25 | 1600 |
| GPT-6.1 Terra | 5-shot | B | 140.53 | 508.04 | 29.74 | 77.81 | 77.52 | 1600 |
| GPT-6.1 Terra | Zero-shot | A | 198.45 | 773.75 | 54.86 | 75.19 | 71.00 | 1600 |
| GPT-6.1 Terra | Zero-shot | B | 134.84 | 494.32 | 45.43 | 76.25 | 72.77 | 1600 |
| GPT-6.1 Terra | Zero-shot + density definition | A | 169.95 | 607.96 | 55.27 | 78.88 | 76.68 | 1600 |
| GPT-6.1 Terra | Zero-shot + density definition | B | 139.23 | 560.31 | 36.13 | 79.62 | 77.68 | 1600 |
| Claude Haiku 5.5 | 5-shot | A | 341.74 | 2024.21 | 91.64 | 74.69 | 73.41 | 1600 |
| Claude Haiku 5.5 | 5-shot | B | 210.94 | 1096.75 | 42.73 | 71.38 | 72.46 | 1600 |
| Claude Haiku 5.5 | Zero-shot | A | 482.64 | 3396.90 | 69.81 | 71.62 | 67.09 | 1600 |
| Claude Haiku 5.5 | Zero-shot | B | 220.62 | 1367.09 | 41.26 | 70.31 | 65.97 | 1600 |
| Claude Haiku 5.5 | Zero-shot + density definition | A | 278.39 | 1845.96 | 49.19 | 76.38 | 74.62 | 1600 |
| Claude Haiku 5.5 | Zero-shot + density definition | B | 206.24 | 1169.95 | 36.75 | 75.44 | 74.55 | 1600 |
| Claude Sonnet 5.5 | 5-shot | A | 149.97 | 465.97 | 62.15 | 77.94 | 78.48 | 1600 |
| Claude Sonnet 5.5 | 5-shot | B | 138.37 | 458.33 | 65.30 | 77.44 | 78.05 | 1600 |
| Claude Sonnet 5.5 | Zero-shot | A | 252.51 | 1626.03 | 45.54 | 77.81 | 78.22 | 1600 |
| Claude Sonnet 5.5 | Zero-shot | B | 198.70 | 1232.68 | 35.97 | 76.56 | 77.36 | 1600 |
| Claude Sonnet 5.5 | Zero-shot + density definition | A | 232.80 | 1551.74 | 41.69 | 78.12 | 79.28 | 1600 |
| Claude Sonnet 5.5 | Zero-shot + density definition | B | 172.88 | 958.47 | 33.97 | 77.88 | 79.29 | 1600 |
| Gemma 4 12B | 5-shot | A | 166.92 | 612.04 | 67.40 | 76.50 | 77.74 | 1600 |
| Gemma 4 12B | 5-shot | B | 229.29 | 1202.91 | 59.68 | 73.69 | 75.42 | 1600 |
| Gemma 4 12B | Zero-shot | A | 142.88 | 503.84 | 46.26 | 73.50 | 69.07 | 1600 |
| Gemma 4 12B | Zero-shot | B | 181.89 | 813.38 | 46.71 | 72.81 | 67.95 | 1600 |
| Gemma 4 12B | Zero-shot + density definition | A | 144.78 | 512.73 | 38.26 | 78.56 | 77.04 | 1600 |
| Gemma 4 12B | Zero-shot + density definition | B | 174.79 | 746.20 | 45.78 | 78.19 | 76.49 | 1600 |
| *YOLO baseline (count only)* | — | — | 223.84 | 710.56 | 48.98 | — | — | 1600 |
| *YOLO counts cut at 300 (first run, replaced)* | — | — | 241.87 | 737.65 | 50.64 | — | — | 1600 |

Short reading of the table (details in the findings documents below):

- **GPT-6.1 Terra has the lowest MAE of any condition (134.84, zero-shot B) and the highest prompted density accuracy (79.62%, density definition B)**, but it does not win everywhere: it leads accuracy in three of the six conditions (Claude Sonnet in the other three) and MAE in three (Gemma 4 12B in two, Claude Sonnet in 5-shot B). It differs from the open models in scale, architecture, serving *and* reasoning, so gaps cannot be attributed to one factor; it is also non-deterministic and was run once per condition.
- **The YOLO count's value depends on the model and the prompt.** For GPT it cuts MAE by 32.1% in zero-shot but not at all with five labelled examples. Models use it differently: LLaVA and Qwen largely copy it, Gemma barely uses it, GPT treats it as a floor and revises upward.
- **A written density definition is not a free win:** a small gain for Qwen, a moderate gain for GPT, a reliability backfire for LLaVA and a severe accuracy drop for Gemma (64.69% → 42.50%).
- **Gemma 4 12B (open, 12B) is competitive with the closed models.** Zero-shot and density-definition Experiment A give the lowest count error of any run without examples or a YOLO count (MAE 142.88 and 144.78); only some GPT runs and Claude Sonnet's 5-shot B are lower, and the density definition lifts its accuracy by 5.1 points (73.50% → 78.56%, the largest gain of any model; the same wording cost Gemma 3 22 points). The YOLO count did **not** help it (it hurts in all three conditions), and in 5-shot B its direct answers stay far too low on big crowds (median 540 against a true 1,558 above 1,000 people). Chain of thought (400-image subset, reported separately in [`gemma4/Chain_of_Thought/`](gemma4/Chain_of_Thought/Gemma4_ChainOfThought_Findings.md) and its [reasoning patterns](gemma4/Chain_of_Thought/Gemma4_ReasoningPatterns.md) and [with vs without the YOLO count](gemma4/Chain_of_Thought/Gemma4_CoT_YOLO_Count_Effect.md)) improves density accuracy only where no class definition is given (+2.5 to +9.5 points), adds nothing when the definition is present, and makes counts worse at about 150 times the generated tokens.
- **Always predicting "High" already scores 66.44%** on density, so density accuracy has to be read against that baseline.

### Fine-tuned models (density classification only)

Image in, one word out (Low / Medium / High); no counts, no YOLO, no reasoning. Trained on part of the official train set (the split is fixed in [`finetune/splits/`](finetune/splits/)), the epoch chosen on held-out validation images, and then every saved model scored **once** on the same 1,600 test images as all the prompted results. Full tables, statistics and caveats: [`finetune/comparison/Test_Results.md`](finetune/comparison/Test_Results.md).

| Model | Training images | Runs | Test accuracy % (sd) | Macro-F1 % | Recall Low / Medium / High % |
|---|---|---|---|---|---|
| Gemma 4 12B, not fine-tuned (same prompt) | 0 | 1 | 74.75 | 54.3 | 33 / 20 / 100 |
| **Gemma 4 12B + LoRA** | 454 (25%) | 3 seeds | 83.19 (0.47) | 74.9 | 58 / 68 / 93 |
| **Gemma 4 12B + LoRA** | 1,817 (all) | 3 seeds | **83.81** (0.39) | 76.4 | 63 / 70 / 92 |
| Gemma 3 4B, not fine-tuned (same prompt) | 0 | 1 | 71.12 | 46.1 | 3 / 55 / 90 |
| **Gemma 3 4B + LoRA** | 454 (25%) | 3 seeds | 81.46 (1.99) | 72.8 | 55 / 67 / 91 |
| **Gemma 3 4B + LoRA** | 1,817 (all) | 3 seeds | **82.48** (1.51) | 74.8 | 62 / 70 / 91 |
| ConvNeXt-tiny (control, no language model) | 1,817 (all) | 5 seeds | 81.92 (0.58) | 72.9 | 59 / 63 / 92 |
| ConvNeXt-tiny (control) | 454 (25%) | 3 seeds | 77.23 (1.28) | 65.3 | 41 / 62 / 90 |
| *Best prompted model (GPT-6.1 Terra, zero-shot + density definition)* | - | 1 | *78.88* | *61.7* | *27 / 54 / 97* |

- **Gemma 4 12B fine-tuned gives the highest accuracy here** (83.8% with all data, 4.9 points above the best image-only prompted result; every tuned run beats the strongest prompted results, McNemar p < 1e-4). Its lead over fine-tuned Gemma 3 4B (1.3 to 1.7 points) is **not** significant with three seeds each; see the [findings](finetune/comparison/Gemma4_12B_FineTune_Findings.md).
- **Fine-tuning a 4B model beats the best prompted frontier model by about 2.6 to 3.6 points** (81.5 to 82.5 vs 78.9), and lifts Gemma 3 4B itself by 10 points over the untuned model. The gap is modest: four of the six Gemma runs are significantly better than the three best prompted results (exact McNemar), the other two are not.
- **A plain image classifier does nearly as well.** ConvNeXt-tiny ties fine-tuned Gemma 3 at full data (Welch p = 0.6); fine-tuned Gemma 4 is ahead of it by a modest 1.9 points (p = 0.002). With only 454 training images both Gemma models are clearly better (81.5 and 83.2 vs 77.2). The models are reported separately and not mixed.
- **More data helps either Gemma little** (Gemma 3: 81.5 to 82.5, p = 0.5; Gemma 4: 83.2 to 83.8, p = 0.15). Low-density recall stays the weakest point (55 to 63%, below prompted Gemma 4 5-shot at 69%).
- Seed variation is up to 2 points (sd), so differences of that size should not be read as real.

---

## Repository map

```
crowd-density-vlm/
├── README.md                 this file
├── docs/                     all findings, experiment design, how to reproduce, roadmap
├── prompts/                  exact prompt text for each of the six conditions
├── data/                     README (how to obtain the data) + test_labels.csv (ground truth + YOLO count, 1,600 rows)
├── support_mapping/          support_mapping.csv: the five support examples used for every test image
├── yolo/                     YOLO baseline predictions / evaluation (+ README on the 300-box limit)
├── pipeline/                 notebooks that produced the YOLO predictions and the support mapping
├── qwen/  llava/  gemma/  gemma4/  gemma4_runpod/  gpt/  claude_haiku/  claude_sonnet/
│   ├── Five_Shot/            notebooks, raw + evaluated CSVs, figures, findings (.md)
│   ├── Zero_Shot/
│   └── Zero_Shot_Density/
├── finetune/                 fine-tuning (density classification): shared split + metrics; gemma3_4b/, gemma4_12b/, convnext/ (code + run results), comparison/ (findings, test results)
├── Final_Comparison/         cross-model report (open-source models) + all_conditions_summary.csv/.md
└── scripts/                  summarize_results.py, extract_prompts.py, gpt_analysis/ (figure + statistics scripts)
```

**File naming:** `{model}_experiment_{A|B}[_zeroshot[_densitydef]].csv` holds the raw responses; the same name with `_evaluated.csv` adds the ground truth (`total_count`, `crowd_density`). Findings documents are named `<Model>_<Condition>_Findings.md`; `*_A_vs_B_Comparison.md` compares the two experiments.

---

## Findings documents

| Model | 5-shot | Zero-shot | Zero-shot + density definition |
|---|---|---|---|
| Qwen2.5-VL-3B | [summary](qwen/Five_Shot/Qwen_Findings_Summary.md) | [A](qwen/Zero_Shot/Qwen_ZeroShot_A_Findings.md), [A vs B](qwen/Zero_Shot/Qwen_ZeroShot_A_vs_B_Comparison.md) | [A](qwen/Zero_Shot_Density/Qwen_DensityDef_ZeroShotA_Findings.md), [B](qwen/Zero_Shot_Density/Qwen_DensityDef_ZeroShotB_Findings.md) |
| LLaVA-Interleave-0.5B | [A](llava/Five_Shot/LLaVA_ExperimentA_Findings.md), [B](llava/Five_Shot/LLaVA_ExperimentB_Findings.md), [A vs B](llava/Five_Shot/LLaVA_A_vs_B_Comparison.md) | [A](llava/Zero_shot/) | [A](llava/Zero_Shot_Density/LLaVA_DensityDef_ZeroShotA_Findings.md), [B](llava/Zero_Shot_Density/LLaVA_DensityDef_ZeroShotB_Findings.md) |
| Gemma 3 (4B) | [A](gemma/Five_Shot/Gemma_ExperimentA_Findings.md), [A vs B](gemma/Five_Shot/Gemma_A_vs_B_Comparison.md) | [A](gemma/Zero_Shot/Gemma_ZeroShot_A_Findings.md), [A vs B](gemma/Zero_Shot/Gemma_ZeroShot_A_vs_B_Comparison.md) | [A](gemma/Zero_Shot_Density/Gemma_DensityDef_ZeroShotA_Findings.md), [B](gemma/Zero_Shot_Density/Gemma_DensityDef_ZeroShotB_Findings.md) |
| GPT-6.1 Terra | [A](gpt/Five_Shot/GPT_ExperimentA_Findings.md), [B](gpt/Five_Shot/GPT_ExperimentB_Findings.md), [A vs B](gpt/Five_Shot/GPT_A_vs_B_Comparison.md) | [A](gpt/Zero_Shot/GPT_ZeroShot_A_Findings.md), [B](gpt/Zero_Shot/GPT_ZeroShot_B_Findings.md), [A vs B](gpt/Zero_Shot/GPT_ZeroShot_A_vs_B_Comparison.md) | [A](gpt/Zero_Shot_Density/GPT_DensityDef_ZeroShotA_Findings.md), [B](gpt/Zero_Shot_Density/GPT_DensityDef_ZeroShotB_Findings.md) |
| Claude Haiku 5.5 | [A](claude_haiku/Five_Shot/Haiku_ExperimentA_Findings.md), [B](claude_haiku/Five_Shot/Haiku_ExperimentB_Findings.md), [A vs B](claude_haiku/Five_Shot/Haiku_A_vs_B_Comparison.md) | [A](claude_haiku/Zero_Shot/Haiku_ZeroShot_A_Findings.md), [B](claude_haiku/Zero_Shot/Haiku_ZeroShot_B_Findings.md), [A vs B](claude_haiku/Zero_Shot/Haiku_ZeroShot_A_vs_B_Comparison.md) | [A](claude_haiku/Zero_Shot_Density/Haiku_DensityDef_ZeroShotA_Findings.md), [B](claude_haiku/Zero_Shot_Density/Haiku_DensityDef_ZeroShotB_Findings.md) |
| Claude Sonnet 5.5 | [A](claude_sonnet/Five_Shot/Sonnet_ExperimentA_Findings.md), [B](claude_sonnet/Five_Shot/Sonnet_ExperimentB_Findings.md), [A vs B](claude_sonnet/Five_Shot/Sonnet_A_vs_B_Comparison.md) | [A](claude_sonnet/Zero_Shot/Sonnet_ZeroShot_A_Findings.md), [B](claude_sonnet/Zero_Shot/Sonnet_ZeroShot_B_Findings.md), [A vs B](claude_sonnet/Zero_Shot/Sonnet_ZeroShot_A_vs_B_Comparison.md) | [A](claude_sonnet/Zero_Shot_Density/Sonnet_DensityDef_ZeroShotA_Findings.md), [B](claude_sonnet/Zero_Shot_Density/Sonnet_DensityDef_ZeroShotB_Findings.md) |
| Gemma 4 12B | [A and B](gemma4/Five_Shot/Gemma4_FiveShot_Findings.md) | [A and B](gemma4/Zero_Shot/Gemma4_ZeroShot_Findings.md) | [A and B](gemma4/Zero_Shot_Density/Gemma4_DensityDef_ZeroShot_Findings.md) |
| Gemma 4 12B, chain of thought (400 images) | [all six conditions](gemma4/Chain_of_Thought/Gemma4_ChainOfThought_Findings.md) | | |
| Fine-tuned Gemma 3 4B, Gemma 4 12B and ConvNeXt control | [test results](finetune/comparison/Test_Results.md), [Gemma 3 4B validation findings](finetune/comparison/Gemma3_4B_FineTune_Findings.md), [Gemma 4 12B findings](finetune/comparison/Gemma4_12B_FineTune_Findings.md) | | |

Cross-model reports: [Final_Comparison/Final_CrossModel_AllConditions_Findings.md](Final_Comparison/Final_CrossModel_AllConditions_Findings.md) (Qwen / LLaVA / Gemma, 12 conditions) and [Final_Comparison/DensityDef_CrossModel_Synthesis.md](Final_Comparison/DensityDef_CrossModel_Synthesis.md). **These two reports have not yet been updated to include GPT-6.1 Terra, Claude Haiku 5.5, Claude Sonnet 5.5 and Gemma 4 12B**; the table above already does. A Gemma 4 direct-vs-chain-of-thought table is in [Final_Comparison/gemma4_direct_vs_cot_summary.md](Final_Comparison/gemma4_direct_vs_cot_summary.md).

---

## Reproducing

See [docs/reproducing.md](docs/reproducing.md). In short: obtain JHU-CROWD++ ([data/README.md](data/README.md)), build `Phase5_Input` with the notebooks in [`pipeline/`](pipeline/), then run the notebook of the condition you want in Colab / Kaggle. API keys (OpenAI) are read from Colab Secrets and are never stored in the repository.

---

## Known issues

1. **The first YOLO run was cut at 300 boxes per image; fixed.** The inference notebook ([`pipeline/Phase4_YOLO_Inference.ipynb`](pipeline/Phase4_YOLO_Inference.ipynb)) does not set `max_det`, so the Ultralytics default of 300 applied and 135 test images had exactly 300. Running YOLO again without the limit changed 133 counts and the baseline (MAE 241.87 → 223.84). The Experiment B answers of all seven prompted models were re-run for those images ([`scripts/yolo_cap_rerun/`](scripts/yolo_cap_rerun/)). The closed models are not deterministic: of unchanged requests re-asked as a check, Claude returned the same count in only 40 of 120 and GPT in 16 of 60, so part of their old/new difference is run-to-run variation. The capped counts are kept in [`yolo/yolo_predictions_capped300.csv`](yolo/yolo_predictions_capped300.csv).
2. **GPT-6.1 Terra is not deterministic** (no `temperature` in reasoning mode) and each condition was run once; run-to-run variance was only spot-checked (Known issue 1). This matters most for small differences, e.g. the GPT density-definition counting change.
3. **Token prices** used for GPT cost figures are third-party-reported and unverified.
4. `qwen/Zero_Shot_Density/` has no `*_evaluated.csv` for Experiment A (`summarize_results.py` recomputes it from the raw CSV).
5. Some notebooks (Qwen and Gemma 5-shot / zero-shot, LLaVA 5-shot B) are not in this repository yet; they live in the author's original `notebooks/` folder.
6. **Fine-tuned and prompted results are not the same kind of comparison.** The fine-tuned models only predict the density class (no count) and are trained on 454 to 1,817 labelled images; the prompted models answer count and density with five examples or none. Both were scored on the same 1,600 test images, but the prompted results are single runs of non-deterministic models, and the fine-tuned results use 3 to 5 seeds. The trained adapters and weights are not in the repository (Gemma 3 4B and ConvNeXt: on the lab PC; Gemma 4 12B: on the author's PC).

---

## Data and licence

The images and annotations come from **JHU-CROWD++** (Sindagi, Yasarla and Patel, IEEE TPAMI 2020); they are **not** included here — see [data/README.md](data/README.md) for how to obtain them under the dataset's own terms. This repository contains only code, prompts, model outputs, derived labels and write-ups. No licence has been chosen for the repository yet.
