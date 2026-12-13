# Everything we did and found



**Question:** can vision-language models (VLMs) count a crowd and judge how dense it is, and does a YOLO count, a few labelled examples, a written definition, chain-of-thought or fine-tuning help?

**Purpose of the YOLO count:** we test whether vision-language models can use the count from an imperfect object detector as extra information, or whether they simply copy its mistakes. Experiment B does not test whether an accurate count would help, so its findings apply to this detector.

All prompted metrics below were recomputed from the saved result CSVs while writing this file; they match [`Final_Comparison/all_conditions_summary.csv`](../Final_Comparison/all_conditions_summary.csv). Significance tests are quoted from the per-model findings documents.

> **Updated 14 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped, and the Experiment B answers of Qwen, LLaVA, Gemma 3, Gemma 4, Claude Haiku 5.5, Claude Sonnet 5.5 and GPT-6.1 Terra were re-run for the 133 images whose count changed and merged with the rest. The closed models are not deterministic: of unchanged requests re-asked as a check, Claude returned the same count in 40 of 120 (20 images × 3 conditions × 2 models) and GPT in 16 of 60.

**Contents:** [1. What we did](#1-what-we-did) · [2. Data and our density annotation](#2-data-and-our-density-annotation) · [3. YOLO baseline](#3-yolo-baseline) · [4. Findings for each model](#4-findings-for-each-model) · [5. Across models](#5-across-models) · [6. Fine-tuning](#6-fine-tuning) · [7. What can and cannot be claimed](#7-what-can-and-cannot-be-claimed)

---

## 1. What we did

| Step | What | Where |
|---|---|---|
| 1 | Added a three-class crowd-density label (Low / Medium / High) to JHU-CROWD++ by hand | section 2 |
| 2 | Ran a YOLOv8s head detector, trained on JHU-CROWD++, on the 1,600 test images (counting baseline and auxiliary input) | `pipeline/`, `yolo/` |
| 3 | Fixed five support examples for every test image | `support_mapping/` |
| 4 | Prompted benchmark: 7 models × 6 conditions × 1,600 images (42 conditions) | `qwen/`, `llava/`, `gemma/`, `gpt/`, `claude_haiku/`, `claude_sonnet/`, `gemma4/` |
| 5 | Chain-of-thought study with Gemma 4 12B: 6 conditions on 400 images, with analysis of 2,400 reasoning traces | `gemma4/Chain_of_Thought/` |
| 6 | Fine-tuning for density only: Gemma 3 4B and Gemma 4 12B (LoRA), ConvNeXt-tiny control | `finetune/` |

**The six conditions.** *5-shot* (five labelled examples), *zero-shot* (test image only, bare labels) and *zero-shot + density definition* (Low / Medium / High described visually). Each comes as **A** (image only) and **B** (image plus the YOLO count).

**Metrics.** Counting: MAE, median absolute error, RMSE, MAPE, bias (predicted minus true; negative means under-counting). Density: accuracy, weighted and macro F1, recall of each class. **Always answering "High" scores 66.44% accuracy**, so read accuracy against that line. **Echo** is how often the answer is exactly the YOLO count.

---

## 2. Data and our density annotation

JHU-CROWD++ provides images and people counts. **We added the `crowd_density` column ourselves:** four annotators, working in four phases, with cross-verification.



| Split | Images | Low / Medium / High |
|---|---|---|
| Train | 2,272 | 208 / 590 / 1,474 |
| Validation | 500 | 33 / 144 / 323 |
| Test | 1,600 | 222 / 315 / 1,063 |
| **All** | **4,372** | 463 / 1,049 / 2,860 |

- **The label is a visual judgement, not a count threshold.** In the test set Low images range from 0 to 2,842 people, Medium from 9 to 2,397 and High from 5 to 9,059. Median counts are 20, 61 and 180.
- **The set is imbalanced:** two thirds of test images are High.
- `train.csv` also has a `confusion` column, filled in 249 rows with values 0, 1 or 2. Its meaning is not documented in the repository. It was not used for training.
- An automated audit of the local data (`finetune/splits/audit_report.txt`) found no missing, duplicate or invalid entries.

---

## 3. YOLO baseline

| Run | MAE | RMSE | MAPE % |
|---|---|---|---|
| No detection limit (current) | 223.84 | 710.56 | 48.98 |
| First run, cut at 300 (replaced) | 241.87 | 737.65 | 50.64 |

- **The detector was trained on this dataset:** YOLOv8s for head detection, trained on JHU-CROWD++ training images (100 epochs, image size 960, batch 2, seed 42). The test images were used only for testing.
- **The first run was cut at 300 boxes per image**, the Ultralytics default, because the inference notebook did not set `max_det`: 135 images (8.4%) had exactly 300, and 99.3% of those truly have more than 300 people (median 759). This was not a design choice; it was noticed only after the runs.
- **Fixed by running YOLO again without the limit:** 133 counts changed (the largest is now 1,378). Even so, YOLO is below the truth on 94.5% of the test images.
- 26 test images have a YOLO count of 0.

---

## 4. Findings for each model

In the tables, "–" means not applicable. Recall is Low / Medium / High.

### 4.1 Qwen2.5-VL-3B (open, 3B, greedy)

| Condition | Exp. | Read | MAE | Median | RMSE | MAPE % | Bias | Acc. % | F1 wtd | F1 macro | Recall L/M/H | Echo % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | 1600 | 404.15 | 111 | 1203.67 | 329.41 | +110 | 67.50 | 63.25 | 44.14 | 15/23/92 | – |
| 5-shot | B | 1600 | 243.58 | 55 | 868.52 | 131.96 | -172 | 58.13 | 58.85 | 44.09 | 27/32/72 | 64.1 |
| Zero-shot | A | 1600 | 725.92 | 76 | 2469.95 | 194.24 | +578 | 66.75 | 54.85 | 29.53 | 2/3/99 | – |
| Zero-shot | B | 1600 | 248.52 | 36 | 906.20 | 66.58 | -141 | 65.81 | 55.71 | 31.31 | 2/6/97 | 47.1 |
| Definition | A | 1600 | 694.18 | 74 | 2692.04 | 174.09 | +531 | 68.00 | 58.02 | 34.60 | 5/7/99 | – |
| Definition | B | 1600 | 241.81 | 39 | 889.40 | 65.16 | -165 | 66.69 | 58.40 | 35.45 | 6/10/96 | 57.7 |

**5-shot**
- A: moderate density accuracy (67.5%), driven by the High class. It over-counts (bias +110).
- B: the YOLO count cuts MAE from 404 to 244 (p = 2.7e-53) but density accuracy **falls** from 67.5% to 58.1%. It copies the YOLO number in 64.1% of answers.

**Zero-shot**
- A: **collapses to "High"** (97.6% of answers). Accuracy 66.75% equals the always-High line. Worst counting of any condition in the project (MAE 726), with outputs of 50,000.
- B: YOLO cuts MAE by 66% (p = 1.4e-47). Density stays collapsed.
- Rank correlation with the truth is higher than in 5-shot (0.79 against 0.49): it orders scenes well but loses the scale.

**Density definition**
- A: small but significant gain (66.75% to 68.00%, McNemar p = 0.0008). Low and Medium recall triple but remain under 8%.
- B: same direction, not significant (p = 0.098). YOLO copying rises from 47% to 58%.

**Behaviour:** all answers follow the required format.

Details: [5-shot](../qwen/Five_Shot/Qwen_Findings_Summary.md), [zero-shot A](../qwen/Zero_Shot/Qwen_ZeroShot_A_Findings.md), [zero-shot A vs B](../qwen/Zero_Shot/Qwen_ZeroShot_A_vs_B_Comparison.md), [definition A](../qwen/Zero_Shot_Density/Qwen_DensityDef_ZeroShotA_Findings.md), [definition B](../qwen/Zero_Shot_Density/Qwen_DensityDef_ZeroShotB_Findings.md)

### 4.2 LLaVA-Interleave-0.5B (open, 0.5B, greedy)

| Condition | Exp. | Read | MAE | Median | RMSE | MAPE % | Bias | Acc. % | F1 wtd | F1 macro | Recall L/M/H | Echo % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | 1577 | 503.34 | 149 | 1184.49 | 1013.03 | +92 | 47.96 | 49.51 | 35.29 | 21/26/60 | – |
| 5-shot | B | 1597 | 307.23 | 75 | 768.82 | 523.31 | -111 | 38.94 | 42.57 | 31.79 | 22/36/43 | 63.0 |
| Zero-shot | A | 617 | 380.67 | 124 | 683.61 | 216.31 | +172 | 12.71 | 2.90 | 7.60 | 100/0/0 | – |
| Zero-shot | B | 1599 | 215.82 | 42 | 649.53 | 51.63 | -206 | 14.56 | 4.65 | 10.35 | 100/3/0 | 95.9 |
| Definition | A | 361 | 411.84 | 174 | 747.17 | 269.81 | +224 | 14.52 | 3.68 | 8.45 | 100/0/0 | – |
| Definition | B | 1598 | 217.02 | 43.5 | 650.52 | 54.05 | -203 | 14.21 | 4.02 | 9.25 | 100/2/0 | 93.9 |

Metrics are computed only on answers that could be read. In zero-shot A and definition A that is a minority, so those rows are not comparable with the rest.

**5-shot**
- A: **copies the support examples.** 81.7% of counts are exactly one of the five example counts, most often the first one shown. Correlation with the truth is about zero.
- B: YOLO cuts MAE from 503 to 307 (p = 6.7e-67) because it now copies YOLO (63.0%) instead of the examples. Density accuracy falls from 48.0% to 38.9%.
- In B, 22.1% of bracketed density words contradict their own digit, for example "1 (Low)".

**Zero-shot**
- A: **format breaks down.** Only 38.6% of answers are usable; 51.3% are free-text sentences and 10.1% are runs of digits. Readable counts are almost all powers of 10 (98.7%).
- B: YOLO restores the format (99.9%) and the model copies it in 95.9% of answers. Density is "Low" for almost every image (14.6% accuracy).
- A test with a different generation setting showed the collapse is not caused by the forced minimum answer length.

**Density definition**
- A: **backfires.** Usable answers drop from 38.6% to 22.6%.
- B: small but significant loss of density accuracy (p = 0.031). Counting unchanged.

Details: [5-shot A](../llava/Five_Shot/LLaVA_ExperimentA_Findings.md), [B](../llava/Five_Shot/LLaVA_ExperimentB_Findings.md), [A vs B](../llava/Five_Shot/LLaVA_A_vs_B_Comparison.md), [zero-shot A](<../llava/Zero_shot/LLaVA_ZeroShot_A_Findings (1).md>), [definition A](../llava/Zero_Shot_Density/LLaVA_DensityDef_ZeroShotA_Findings.md), [definition B](../llava/Zero_Shot_Density/LLaVA_DensityDef_ZeroShotB_Findings.md). Zero-shot B has no findings document of its own.

### 4.3 Gemma 3 4B (open, 4B, greedy)

| Condition | Exp. | Read | MAE | Median | RMSE | MAPE % | Bias | Acc. % | F1 wtd | F1 macro | Recall L/M/H | Echo % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | 1600 | 264.87 | 53 | 950.48 | 104.21 | -57 | 69.00 | 67.15 | 47.47 | 7/60/85 | – |
| 5-shot | B | 1600 | 228.92 | 44 | 868.59 | 88.51 | -153 | 66.56 | 62.34 | 40.87 | 2/42/87 | 1.8 |
| Zero-shot | A | 1599 | 332.24 | 44 | 2687.40 | 61.82 | -49 | 64.69 | 63.17 | 42.53 | 2/63/78 | – |
| Zero-shot | B | 1600 | 222.54 | 37 | 867.36 | 55.78 | -183 | 64.62 | 63.23 | 42.94 | 2/67/77 | 1.3 |
| Definition | A | 1599 | 326.50 | 52 | 2397.06 | 66.12 | -106 | 42.50 | 42.85 | 30.97 | 1/90/37 | – |
| Definition | B | 1600 | 232.01 | 38 | 910.75 | 57.87 | -187 | 37.31 | 36.19 | 26.88 | 0/94/28 | 0.8 |

**5-shot**
- A: best of the three small open models. Every answer readable, no copying of examples.
- B: YOLO lowers MAE modestly (265 to 229, p = 1.7e-6). It copies YOLO in just 1.8% of answers. Density accuracy falls from 69.0% to 66.6%, about the always-High level.

**Zero-shot**
- A: keeps some Medium/High discrimination (recall 63% and 78%) but loses Low (1.8%). Extreme outputs up to 75,000.
- B: the counting gain is **borderline** (rank test p = 0.028, t-test p = 0.059). Density accuracy is practically the same as A.

**Density definition**
- A: **severe loss**, 64.69% to 42.50% (p = 1e-56). High images are relabelled Medium.
- B: worse still, 64.62% with bare labels to 37.31% (p = 4e-76). The model never answers Low.
- Likely reason: the written rule overrode a better judgement the model already had.

Details: [5-shot A](../gemma/Five_Shot/Gemma_ExperimentA_Findings.md), [A vs B](../gemma/Five_Shot/Gemma_A_vs_B_Comparison.md), [zero-shot A](../gemma/Zero_Shot/Gemma_ZeroShot_A_Findings.md), [A vs B](../gemma/Zero_Shot/Gemma_ZeroShot_A_vs_B_Comparison.md), [definition A](../gemma/Zero_Shot_Density/Gemma_DensityDef_ZeroShotA_Findings.md), [definition B](../gemma/Zero_Shot_Density/Gemma_DensityDef_ZeroShotB_Findings.md)

### 4.4 GPT-6.1 Terra (closed, medium reasoning, Batch API)

| Condition | Exp. | Read | MAE | Median | RMSE | MAPE % | Bias | Acc. % | F1 wtd | F1 macro | Recall L/M/H | Echo % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | 1600 | 140.21 | 28 | 599.80 | 50.17 | +52 | 77.81 | 77.25 | 67.69 | 60/44/91 | – |
| 5-shot | B | 1600 | 140.53 | 21.5 | 508.04 | 29.74 | -55 | 77.81 | 77.52 | 68.06 | 60/48/90 | 21.0 |
| Zero-shot | A | 1600 | 198.45 | 33 | 773.75 | 54.86 | +162 | 75.19 | 71.00 | 55.27 | 33/22/100 | – |
| Zero-shot | B | 1600 | 134.84 | 21 | 494.32 | 45.43 | +1 | 76.25 | 72.77 | 57.79 | 34/29/99 | 16.8 |
| Definition | A | 1600 | 169.95 | 30 | 607.96 | 55.27 | +130 | 78.88 | 76.68 | 61.73 | 27/54/97 | – |
| Definition | B | 1600 | 139.23 | 22 | 560.31 | 36.13 | -8 | 79.62 | 77.68 | 63.53 | 29/57/97 | 18.7 |

**5-shot**
- A: beats YOLO on all three counting metrics without using it. The examples double Low and Medium recall compared with zero-shot.
- B: MAE does not move (140 to 141) but MAPE falls from 50% to 30%. Density accuracy is identical (77.81%). Counting improves up to 500 people and gets worse above that.

**Zero-shot**
- A: strong counting but it over-counts large crowds (+1,308 on average above 1,000 people). Answers "High" for 83.6% of images.
- B: **lowest MAE of the whole study** (134.84; 32.1% below A, p = 3e-28). It treats the YOLO count as a floor: 99.6% of answers are at or above it, and only 16.8% copy it. It copies far more often where YOLO found over 300 people (53%).

**Density definition**
- A: 75.19% to 78.88% (p = 1.9e-5), almost all from Medium recall (22% to 54%), at some cost to Low.
- B: **highest prompted accuracy, 79.62%** (p = 1.3e-4). Counting unchanged.

**Behaviour:** perfect format, no placeholder numbers, no 21,482 (section 5.6). Cost about $16 for all six conditions (token prices unverified).

Details: [5-shot A](../gpt/Five_Shot/GPT_ExperimentA_Findings.md), [B](../gpt/Five_Shot/GPT_ExperimentB_Findings.md), [A vs B](../gpt/Five_Shot/GPT_A_vs_B_Comparison.md), [zero-shot A](../gpt/Zero_Shot/GPT_ZeroShot_A_Findings.md), [B](../gpt/Zero_Shot/GPT_ZeroShot_B_Findings.md), [A vs B](../gpt/Zero_Shot/GPT_ZeroShot_A_vs_B_Comparison.md), [definition A](../gpt/Zero_Shot_Density/GPT_DensityDef_ZeroShotA_Findings.md), [definition B](../gpt/Zero_Shot_Density/GPT_DensityDef_ZeroShotB_Findings.md)

### 4.5 Claude Haiku 5.5 (closed, medium effort, Batch API)

| Condition | Exp. | Read | MAE | Median | RMSE | MAPE % | Bias | Acc. % | F1 wtd | F1 macro | Recall L/M/H | Echo % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | 1600 | 341.74 | 47 | 2024.21 | 91.64 | +214 | 74.69 | 73.41 | 58.99 | 32/45/92 | – |
| 5-shot | B | 1600 | 210.94 | 28 | 1096.75 | 42.73 | -80 | 71.38 | 72.46 | 61.07 | 40/60/81 | 13.0 |
| Zero-shot | A | 1600 | 482.64 | 32 | 3396.90 | 69.81 | +369 | 71.62 | 67.09 | 47.78 | 18/23/97 | – |
| Zero-shot | B | 1600 | 220.62 | 28 | 1367.09 | 41.26 | -10 | 70.31 | 65.97 | 46.25 | 16/24/95 | 15.1 |
| Definition | A | 1600 | 278.39 | 29 | 1845.96 | 49.19 | +131 | 76.38 | 74.62 | 59.18 | 25/53/94 | – |
| Definition | B | 1600 | 206.24 | 26 | 1169.95 | 36.75 | -60 | 75.44 | 74.55 | 59.70 | 26/60/90 | 6.3 |

**5-shot**
- A: good density (74.7%) but **worse than YOLO on all three counting metrics**, from a few huge outputs such as 60,000. It answered directly, without visible thinking, on 94% of images.
- B: YOLO cuts MAE by 38% (p = 3e-16) and lowers density accuracy by 3.3 points (p = 0.001).

**Zero-shot**
- A: typical error is small (median 32) but the tail is the worst in the study (maximum 87,412; 15 answers above 10,000 give 56% of all error).
- B: YOLO more than halves MAE (483 to 221) and RMSE. Density slightly lower (p = 0.040).

**Density definition**
- A: 71.62% to 76.38% (p = 2.5e-8). Counting also improved, which cannot be credited to the prompt: the model is not deterministic and thought far less with the longer prompt.
- B: 70.31% to 75.44% (p = 1.1e-7). YOLO copying falls from 15% to 6%.

**Behaviour:** heavy use of round and stock numbers (412, 1200, 180). Cheapest closed model: about $0.80 for all six conditions.

Details: [5-shot A](../claude_haiku/Five_Shot/Haiku_ExperimentA_Findings.md), [B](../claude_haiku/Five_Shot/Haiku_ExperimentB_Findings.md), [A vs B](../claude_haiku/Five_Shot/Haiku_A_vs_B_Comparison.md), [zero-shot A](../claude_haiku/Zero_Shot/Haiku_ZeroShot_A_Findings.md), [B](../claude_haiku/Zero_Shot/Haiku_ZeroShot_B_Findings.md), [A vs B](../claude_haiku/Zero_Shot/Haiku_ZeroShot_A_vs_B_Comparison.md), [definition A](../claude_haiku/Zero_Shot_Density/Haiku_DensityDef_ZeroShotA_Findings.md), [definition B](../claude_haiku/Zero_Shot_Density/Haiku_DensityDef_ZeroShotB_Findings.md)

### 4.6 Claude Sonnet 5.5 (closed, medium effort, Batch API)

| Condition | Exp. | Read | MAE | Median | RMSE | MAPE % | Bias | Acc. % | F1 wtd | F1 macro | Recall L/M/H | Echo % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | 1600 | 149.97 | 28 | 465.97 | 62.15 | +20 | 77.94 | 78.48 | 70.01 | 59/60/87 | – |
| 5-shot | B | 1600 | 138.37 | 22 | 458.33 | 65.30 | -20 | 77.44 | 78.05 | 69.58 | 61/58/87 | 1.5 |
| Zero-shot | A | 1600 | 252.51 | 26 | 1626.03 | 45.54 | +173 | 77.81 | 78.22 | 66.54 | 35/78/87 | – |
| Zero-shot | B | 1600 | 198.70 | 22 | 1232.68 | 35.97 | +87 | 76.56 | 77.36 | 66.17 | 36/79/84 | 1.3 |
| Definition | A | 1600 | 232.80 | 26 | 1551.74 | 41.69 | +126 | 78.12 | 79.28 | 70.75 | 52/77/84 | – |
| Definition | B | 1600 | 172.88 | 22 | 958.47 | 33.97 | +41 | 77.88 | 79.29 | 71.78 | 58/77/82 | 1.6 |

**5-shot**
- A: close to GPT on density (77.94% against 77.81%) and MAE (150 against 140).
- B: small counting gain (150 to 138, p = 4e-12), no density change (p = 0.47).

**Zero-shot**
- A: **best bare-label density** of any model (77.81%), with 78% Medium recall. Counting has a heavy tail (MAE 253).
- B: MAE falls to 199 (rank test p = 2e-14; t-test not significant). Density slips by 1.3 points (borderline, p = 0.052).

**Density definition**
- A: no change in accuracy (p = 0.78). It moves correct answers from High to Low (Low recall 35% to 52%).
- B: +1.3 points, not significant (p = 0.19). Low recall 36% to 58%. Lowest MAPE of this condition.

**Behaviour:** answered without visible thinking almost always. About $10 for all six conditions.

Details: [5-shot A](../claude_sonnet/Five_Shot/Sonnet_ExperimentA_Findings.md), [B](../claude_sonnet/Five_Shot/Sonnet_ExperimentB_Findings.md), [A vs B](../claude_sonnet/Five_Shot/Sonnet_A_vs_B_Comparison.md), [zero-shot A](../claude_sonnet/Zero_Shot/Sonnet_ZeroShot_A_Findings.md), [B](../claude_sonnet/Zero_Shot/Sonnet_ZeroShot_B_Findings.md), [A vs B](../claude_sonnet/Zero_Shot/Sonnet_ZeroShot_A_vs_B_Comparison.md), [definition A](../claude_sonnet/Zero_Shot_Density/Sonnet_DensityDef_ZeroShotA_Findings.md), [definition B](../claude_sonnet/Zero_Shot_Density/Sonnet_DensityDef_ZeroShotB_Findings.md)

### 4.7 Gemma 4 12B (open, 12B, greedy direct answers, vLLM)

| Condition | Exp. | Read | MAE | Median | RMSE | MAPE % | Bias | Acc. % | F1 wtd | F1 macro | Recall L/M/H | Echo % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | 1600 | 166.92 | 35 | 612.04 | 67.40 | -37 | 76.50 | 77.74 | 70.06 | 69/63/82 | – |
| 5-shot | B | 1600 | 229.29 | 31 | 1202.91 | 59.68 | -122 | 73.69 | 75.42 | 67.59 | 61/68/78 | 10.7 |
| Zero-shot | A | 1600 | 142.88 | 29.5 | 503.84 | 46.26 | -74 | 73.50 | 69.07 | 51.99 | 27/21/99 | – |
| Zero-shot | B | 1600 | 181.89 | 25 | 813.38 | 46.71 | -32 | 72.81 | 67.95 | 49.77 | 24/19/99 | 5.9 |
| Definition | A | 1600 | 144.78 | 28 | 512.73 | 38.26 | -65 | 78.56 | 77.04 | 64.72 | 41/44/96 | – |
| Definition | B | 1600 | 174.79 | 26 | 746.20 | 45.78 | -64 | 78.19 | 76.49 | 63.48 | 40/43/97 | 8.4 |

**5-shot**
- A: the only Gemma 4 condition that does not lean towards "High". Low recall 69%, the best of any model that still separates the classes.
- B: **YOLO hurts**: accuracy 76.50% to 73.69% (p = 0.0017), MAE 167 to 229. On crowds above 1,000 its answers stay far too low (median 540 against a true median of 1,558).

**Zero-shot**
- A: lowest zero-shot MAE of any model (142.88) and beats YOLO on all three metrics. Answers "High" for 84% of images.
- B: YOLO does not help (MAE up, not significant in the rank test; accuracy slightly down, p = 0.035).

**Density definition**
- A: 73.50% to **78.56%** (p = 1.7e-12), the largest gain of any model in A.
- B: 72.81% to 78.19% (p = 6.5e-14).

Details: [5-shot](../gemma4/Five_Shot/Gemma4_FiveShot_Findings.md), [zero-shot](../gemma4/Zero_Shot/Gemma4_ZeroShot_Findings.md), [definition](../gemma4/Zero_Shot_Density/Gemma4_DensityDef_ZeroShot_Findings.md)

#### Chain of thought (400 images, sampled, 2,048-token reasoning budget)

| Condition | Exp. | Accuracy direct → reasoning | p | Median error direct → reasoning |
|---|---|---|---|---|
| 5-shot | A | 77.50 → 81.00 | 0.070 | 40 → 69.5 |
| 5-shot | B | 71.25 → **80.75** | <0.0001 | 34.5 → 42.5 |
| Zero-shot | A | 74.25 → 76.75 | 0.087 | 35 → 44 |
| Zero-shot | B | 74.00 → 76.75 | 0.061 | 27 → 35.5 |
| Definition | A | 81.50 → 78.75 | 0.061 | 32 → 40 |
| Definition | B | 80.25 → 80.00 | 1.0 | 30.5 → 36 |

- Reasoning helps density only when the prompt has no definition; the only significant gain is 5-shot B.
- **A written definition is worth more than reasoning** and costs nothing.
- Counting gets worse: median error rises in all six. Reasoning generates about 150 times more text.
- 50–81% of traces hit the budget. The model counts people one by one, runs out, and the final number is wherever the list stopped. Outputs reach 85,432.
- Medium crowds do not improve.
- With reasoning, the YOLO count no longer changes density accuracy, and the typical counting error improves with it. The model notices an under-count about half the time and revises upward.

**Patterns in the reasoning text** (keyword counts on 2,400 traces):
1. A fixed template that changes with the prompt (89.5% open the same way).
2. In zero-shot A, half the traces list people with pixel coordinates.
3. Three strategies by crowd size: list one by one (48%), estimate by blocks (32%), other (20%).
4. For huge crowds it says counting is impossible, then picks a number.
5. Number lists run past what the image shows.
6. Repeated recounting; a revised total is closer to the truth only 49% of the time.
7. The density label follows the look of the crowd and is often stated before counting ends.

Details: [chain of thought](../gemma4/Chain_of_Thought/Gemma4_ChainOfThought_Findings.md), [with vs without YOLO](../gemma4/Chain_of_Thought/Gemma4_CoT_YOLO_Count_Effect.md), [reasoning patterns](../gemma4/Chain_of_Thought/Gemma4_ReasoningPatterns.md)

---

## 5. Across models

In the tables below, every B column uses the uncapped YOLO counts.

### 5.1 Density accuracy (%)

| Model | 5-shot A | 5-shot B | Zero-shot A | Zero-shot B | Definition A | Definition B |
|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 67.50 | 58.13 | 66.75 | 65.81 | 68.00 | 66.69 |
| LLaVA-Interleave-0.5B | 47.96 | 38.94 | 12.71 | 14.56 | 14.52 | 14.21 |
| Gemma 3 (4B) | 69.00 | 66.56 | 64.69 | 64.62 | 42.50 | 37.31 |
| GPT-6.1 Terra | 77.81 | 77.81 | 75.19 | 76.25 | 78.88 | 79.62 |
| Claude Haiku 5.5 | 74.69 | 71.38 | 71.62 | 70.31 | 76.38 | 75.44 |
| Claude Sonnet 5.5 | 77.94 | 77.44 | 77.81 | 76.56 | 78.12 | 77.88 |
| Gemma 4 12B | 76.50 | 73.69 | 73.50 | 72.81 | 78.56 | 78.19 |

### 5.2 Density macro-F1 (%)

| Model | 5-shot A | 5-shot B | Zero-shot A | Zero-shot B | Definition A | Definition B |
|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 44.14 | 44.09 | 29.53 | 31.31 | 34.60 | 35.45 |
| LLaVA-Interleave-0.5B | 35.29 | 31.79 | 7.60 | 10.35 | 8.45 | 9.25 |
| Gemma 3 (4B) | 47.47 | 40.87 | 42.53 | 42.94 | 30.97 | 26.88 |
| GPT-6.1 Terra | 67.69 | 68.06 | 55.27 | 57.79 | 61.73 | 63.53 |
| Claude Haiku 5.5 | 58.99 | 61.07 | 47.78 | 46.25 | 59.18 | 59.70 |
| Claude Sonnet 5.5 | 70.01 | 69.58 | 66.54 | 66.17 | 70.75 | 71.78 |
| Gemma 4 12B | 70.06 | 67.59 | 51.99 | 49.77 | 64.72 | 63.48 |

### 5.3 Counting MAE

| Model | 5-shot A | 5-shot B | Zero-shot A | Zero-shot B | Definition A | Definition B |
|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 404.15 | 243.58 | 725.92 | 248.52 | 694.18 | 241.81 |
| LLaVA-Interleave-0.5B | 503.34 | 307.23 | 380.67 | 215.82 | 411.84 | 217.02 |
| Gemma 3 (4B) | 264.87 | 228.92 | 332.24 | 222.54 | 326.50 | 232.01 |
| GPT-6.1 Terra | 140.21 | 140.53 | 198.45 | 134.84 | 169.95 | 139.23 |
| Claude Haiku 5.5 | 341.74 | 210.94 | 482.64 | 220.62 | 278.39 | 206.24 |
| Claude Sonnet 5.5 | 149.97 | 138.37 | 252.51 | 198.70 | 232.80 | 172.88 |
| Gemma 4 12B | 166.92 | 229.29 | 142.88 | 181.89 | 144.78 | 174.79 |

### 5.4 Counting MAPE (%)

| Model | 5-shot A | 5-shot B | Zero-shot A | Zero-shot B | Definition A | Definition B |
|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 329.41 | 131.96 | 194.24 | 66.58 | 174.09 | 65.16 |
| LLaVA-Interleave-0.5B | 1013.03 | 523.31 | 216.31 | 51.63 | 269.81 | 54.05 |
| Gemma 3 (4B) | 104.21 | 88.51 | 61.82 | 55.78 | 66.12 | 57.87 |
| GPT-6.1 Terra | 50.17 | 29.74 | 54.86 | 45.43 | 55.27 | 36.13 |
| Claude Haiku 5.5 | 91.64 | 42.73 | 69.81 | 41.26 | 49.19 | 36.75 |
| Claude Sonnet 5.5 | 62.15 | 65.30 | 45.54 | 35.97 | 41.69 | 33.97 |
| Gemma 4 12B | 67.40 | 59.68 | 46.26 | 46.71 | 38.26 | 45.78 |

LLaVA's zero-shot A and definition A cells cover only the readable answers.

### 5.5 What each addition does

**YOLO count (A to B)**
- Helps counting most where the model is weakest on its own: Qwen, LLaVA and Haiku gain a lot; GPT and Sonnet gain in zero-shot but little or nothing with five examples; Gemma 3 gains less; Gemma 4 is worse with it.
- **It gives no meaningful density gain.** Among usable runs the only significant one is GPT zero-shot (+1.1 points, p = 0.036).
- Models use it differently: LLaVA and Qwen copy it; GPT, Sonnet and Haiku treat it as a floor and revise upward; Gemma 3 mostly ignores it.

**Five support examples (against zero-shot)**
- Mainly teach where the dataset puts its class boundaries: Low recall rises for every model.
- They improve counting a lot for Sonnet, and for GPT without the YOLO count (198 to 140). For Gemma 4 the zero-shot count is better.

**Density definition (against bare labels, accuracy change in A / B)**

| Model | A | B | Outcome |
|---|---|---|---|
| Gemma 4 12B | +5.1 | +5.4 | clear gain |
| Claude Haiku 5.5 | +4.8 | +5.1 | clear gain |
| GPT-6.1 Terra | +3.7 | +3.4 | clear gain |
| Qwen2.5-VL-3B | +1.3 | +0.9 | small (B not significant) |
| Claude Sonnet 5.5 | +0.3 | +1.3 | no significant change |
| LLaVA-Interleave-0.5B | not comparable | −0.4 | format breaks in A |
| Gemma 3 4B | −22.2 | −27.3 | severe harm |

The same words help, do nothing or harm depending on what the model already did without them. Gemma 3 and its successor Gemma 4 react in opposite ways.

### 5.6 Image 3411: the 21,482 answer is explained

Test image 3411 (true count 105) was answered **21,482 in all 12 Qwen and Gemma 3 conditions**. **The number "21,482" is printed in large text on the image** (an arena crowd, with the number overlaid in the top-left corner). Both models read the text and reported it as the count, even when given an accurate YOLO count of 110. GPT, both Claude models, Gemma 4 and LLaVA (where its answer was readable) did not.

This is a text-reading failure, not a random hallucination. That one answer adds about 13 to the MAE of each of those 12 conditions.

### 5.7 Which model is best

| Criterion | Best prompted result |
|---|---|
| Lowest MAE | GPT-6.1 Terra, zero-shot B: 134.84 |
| Lowest MAE, image only | GPT-6.1 Terra, 5-shot A: 140.21 |
| Lowest MAPE | GPT-6.1 Terra, 5-shot B: 29.74% |
| Highest density accuracy | GPT-6.1 Terra, definition B: 79.62% |
| Highest density accuracy, image only | GPT-6.1 Terra, definition A: 78.88% |
| Highest macro-F1 | Claude Sonnet 5.5, definition B: 71.78% |
| Best open-weight model | Gemma 4 12B |

GPT does not win every condition. It has the highest accuracy in three of the six and Sonnet in the other three; the lowest MAE is GPT's in three, Gemma 4's in two and Sonnet's in one (5-shot B).

---

## 6. Fine-tuning

**Task:** image in, one word out (Low / Medium / High). No counts, no YOLO, no reasoning.

**Protocol:** training on `fit` (1,817 images, or a 454-image quarter of it), epoch chosen on 455 holdout images, a further check on the 500 official validation images, then **each saved model scored once on the 1,600 test images**. All runs are reported.

**Recipe:** LoRA rank 16 on the language model, vision tower frozen, 3 epochs, learning rate 1e-4, effective batch 16. Gemma 3 at 896×896 on an RTX 3090; Gemma 4 at 768×768 on a RunPod A40. ConvNeXt-tiny at 384×384, 12 epochs.

### 6.1 Test results

| Model | Training images | Runs | Accuracy % (sd) | Macro-F1 % | Recall L / M / H % |
|---|---|---|---|---|---|
| **Gemma 4 12B + LoRA** | 1,817 | 3 | **83.81** (0.39) | 76.40 | 63 / 70 / 92 |
| Gemma 4 12B + LoRA | 454 | 3 | 83.19 (0.47) | 74.88 | 58 / 68 / 93 |
| Gemma 4 12B, untuned | 0 | 1 | 74.75 | 54.33 | 33 / 20 / 100 |
| Gemma 3 4B + LoRA | 1,817 | 3 | 82.48 (1.51) | 74.82 | 62 / 70 / 91 |
| Gemma 3 4B + LoRA | 454 | 3 | 81.46 (1.99) | 72.79 | 55 / 67 / 91 |
| Gemma 3 4B, untuned | 0 | 1 | 71.12 | 46.05 | 3 / 55 / 90 |
| ConvNeXt-tiny | 1,817 | 5 | 81.92 (0.58) | 72.89 | 59 / 63 / 92 |
| ConvNeXt-tiny | 454 | 3 | 77.23 (1.28) | 65.25 | 41 / 62 / 90 |
| *Best image-only prompted (GPT)* | – | 1 | *78.88* | *61.73* | *27 / 54 / 97* |

The best prompted result with the YOLO count is GPT at 79.62%.

Per seed: Gemma 4 all 83.38, 84.12, 83.94; Gemma 4 quarter 83.25, 83.62, 82.69; Gemma 3 all 80.88, 82.69, 83.88; Gemma 3 quarter 81.81, 83.25, 79.31; ConvNeXt all 82.62, 81.44, 82.00, 82.31, 81.25; ConvNeXt quarter 76.12, 76.94, 78.62.

### 6.2 Findings

**Gemma 3 4B**
- Fine-tuning adds about 10 points over the untuned model (p = 1e-20).
- On average, 454 images are enough to pass the best prompted models.
- Of its six runs, four are significantly better than the three best image-only prompted results; two are not.
- Four times more data helps little (81.5 to 82.5, p = 0.52).

**Gemma 4 12B**
- Fine-tuning adds 8 to 9 points over the untuned model.
- All six tuned runs beat the four strongest image-only prompted results (p < 1e-4).
- Its lead over Gemma 3 (1.3 to 1.7 points) is **not significant** with three seeds each. It is steadier across seeds.
- Ahead of ConvNeXt by 1.9 points with all data (p = 0.002).
- More data helps little (83.19 to 83.81, p = 0.15).

**ConvNeXt-tiny (image classifier with no language model)**
- With all data it **ties fine-tuned Gemma 3**.
- With a quarter of the data it falls to 77.2%, so the Gemma models are more data-efficient.
- Larger backbones (small, base) did not help (one run each, validation only).

**All families**
- Most errors are between neighbouring classes. About 35–40% of Low images are called Medium.
- Official validation accuracy predicted test accuracy within about 1 point. Holdout accuracy was optimistic, by up to 3.4 points for Gemma 4.
- Prior correction was unreliable (−7.7 to +2.7 points for Gemma 3 and ConvNeXt, under 0.6 for Gemma 4), so raw predictions are the headline.
- Averaging ConvNeXt with Gemma 3 reached 85.8% on validation. This was exploratory, never tested, and by decision not used: the project does not combine models.

**Cost and time:** Gemma 4 about $3.9 of RunPod time in total; Gemma 3 about 75 minutes per quarter run and 3 h 10 min per full run; ConvNeXt 2 minutes.

**Not done:** the planned LoRA-rank and 50%-data ablations.

Details: [test results](../finetune/comparison/Test_Results.md), [Gemma 3 validation findings](../finetune/comparison/Gemma3_4B_FineTune_Findings.md), [Gemma 4 findings](../finetune/comparison/Gemma4_12B_FineTune_Findings.md), [protocol](../finetune/README.md)

---

## 7. What can and cannot be claimed

**Supported**
- On average, fine-tuned Gemma 3 and Gemma 4 are more accurate than every prompted condition (best prompted: 79.62% with the YOLO count, 78.88% image only).
- A plain image classifier does nearly as well as a fine-tuned VLM when about 1,800 labelled images are available.
- Fine-tuned VLMs need fewer labels than the image classifier.
- A written density definition can help, do nothing or seriously harm, depending on the model.
- The YOLO count helps counting for some models and does not improve density in any meaningful way.
- Chain-of-thought is not a general upgrade for this task.
- Low and Medium crowds are the hard classes for every model.

**Not supported**
- That fine-tuned Gemma 4 is better than fine-tuned Gemma 3 (not significant).
- That the closed models are better *because of* any one factor: they differ in size, serving and reasoning at once.
- Small differences between closed-model conditions: each was run once. Run-to-run variation was never measured on the full set, and on 20 unchanged images Claude returned the same count in only 3 to 10 per condition and GPT in 5 or 6.
- Any statement about what an accurate count would do: even without the 300 limit, the detector under-counts most test images.

---

