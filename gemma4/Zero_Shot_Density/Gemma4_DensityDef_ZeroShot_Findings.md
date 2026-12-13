# Gemma 4 12B — Zero-Shot + Density Definition, Experiments A and B (direct answers, full test set)

**Status:** Complete on the full 1,600-image test set, both experiments. No support images. The system prompt is the zero-shot prompt with one change: the bare labels (`0 = Low, 1 = Medium, 2 = High`) are replaced by the explicit visual definition used for all models ("judge by how visually packed the crowd appears, not by exact count"; Low = people clearly separated; Medium = moderately close; High = tightly packed). `google/gemma-4-12B-it`, bf16, vLLM, **direct answer**, **greedy**, 64 new tokens max. **A** = image only; **B** = image + YOLO count. Chain of thought (400-image subset): [`../Chain_of_Thought/Gemma4_ChainOfThought_Findings.md`](../Chain_of_Thought/Gemma4_ChainOfThought_Findings.md).

Comparison baseline: Gemma 4's own zero-shot run with the bare-label prompt ([`../Zero_Shot/Gemma4_ZeroShot_Findings.md`](../Zero_Shot/Gemma4_ZeroShot_Findings.md)). Result files: `gemma4_experiment_{A,B}_zeroshot_densitydef[_evaluated].csv`. Figures: `gemma4DD_AB_fig1..4_*.png`.

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones.

---

## 1. Headline Results

| Metric | A: old prompt | **A: with definition** | B: old prompt | **B: with definition** |
|---|---|---|---|---|
| MAE | 142.88 | **144.78** | 181.89 | **174.79** |
| RMSE | 503.84 | **512.73** | 813.38 | **746.20** |
| MAPE | 46.26% | **38.26%** | 46.71% | **45.78%** |
| Density accuracy | 73.50% | **78.56%** | 72.81% | **78.19%** |
| Density precision | 72.24% | 79.20% | 70.82% | 78.56% |
| Density F1 | 69.07% | **77.04%** | 67.95% | **76.49%** |
| Recall Low / Medium / High | 27.5 / 21.0 / 98.7 | **41.4 / 44.4** / 96.4 | 24.3 / 19.0 / 98.9 | **39.6 / 42.5** / 96.8 |
| Pearson r / Spearman ρ | 0.779 / 0.950 | 0.780 / 0.952 | 0.668 / 0.935 | 0.625 / 0.937 |
| Valid predictions | 1600 | 1600 | 1600 | 1600 |

**The definition raises density accuracy by 5.1 points (A) and 5.4 points (B)** and F1 by 8.0 and 8.5 points. On the same images: **109 fixed against 28 broken in A (McNemar p = 1.7e-12), 112 against 26 in B (p = 6.5e-14).** Counting is essentially unchanged in A (mean error 142.88 → 144.78, median error 29.5 → 28.0; the paired Wilcoxon test is significant, p = 3e-11, because most images shift by a few people in both directions) and slightly better in B (mean 181.89 → 174.79). Both new accuracies are far above the always-"High" baseline of 66.44% (p < 1e-10), and the bootstrap 95% intervals are 76.5–80.6% (A) and 76.1–80.2% (B).

**Against YOLO** (MAE 223.84, RMSE 710.56, MAPE 48.98%): A beats YOLO on **all three** (144.78 / 512.73 / 38.26%); B beats it on MAE and MAPE, but not on RMSE (746.20 vs 710.56).

## 2. Response Reliability: Perfect

All 3,200 responses finished normally, 100% parsed, 0 errors, longest answer 14 tokens. Mean prompt 489 (A) / 515 (B) tokens.

## 3. Density Classification: The Definition Rebalances the Classes

Confusion matrices, with definition (rows = truth):

| A | Pred Low | Pred Medium | Pred High |   | B | Pred Low | Pred Medium | Pred High |
|---|---|---|---|---|---|---|---|---|
| **True Low** | 92 | 120 | 10 | | **True Low** | 88 | 127 | 7 |
| **True Medium** | 2 | 140 | 173 | | **True Medium** | 3 | 134 | 178 |
| **True High** | 0 | 38 | 1025 | | **True High** | 1 | 33 | 1029 |

Predicted distribution (Low / Medium / High): A 94 / 298 / 1208, B 92 / 294 / 1214, against the bare-label 62 / 201 / 1337 and the truth 222 / 315 / 1063. Medium recall doubles (21.0 → 44.4%) and Low recall rises by 14 points, for a 2.3-point loss in High recall. The main remaining error is still Medium → High (173 of 315) and Low → Medium (120 of 222): the model reads "tightly packed" at a lower crowding level than the dataset's labels do.

## 4. Experiment A vs B

| | A | B | Test |
|---|---|---|---|
| Density accuracy | 78.56% | 78.19% | McNemar 22 vs 16 images, p = 0.42 (no difference) |
| MAE | 144.78 | 174.79 | Wilcoxon on |error| p = 0.002 |
| MAE Low / Medium / High | 20.4 / 52.4 / 198.1 | 26.5 / 79.5 / 234.0 | |
| Median predicted / true on crowds > 1,000 | 0.65 | 0.61 | |

As in the other two conditions, **the YOLO count brings no density gain and adds counting error.** Unlike 5-shot, there is no anchoring on the YOLO count (the median prediction on crowds above 1,000 people is 1,142 against a true median of 1,558, while the median YOLO count there is 296.5).

## 5. Against the Other Models: The Same Intervention

Density accuracy, Experiment A, old → new prompt:

| Model | Old prompt | New prompt | Outcome |
|---|---|---|---|
| Qwen2.5-VL-3B | 66.75% | 68.00% | small improvement |
| LLaVA-Interleave-0.5B | 12.71% | 14.52% | not comparable (reliability) |
| Gemma 3 (4B) | 64.69% | 42.50% | severe decline |
| GPT-6.1 Terra | 75.19% | 78.88% | moderate improvement |
| Claude Haiku 5.5 | 71.62% | 76.38% | moderate improvement |
| Claude Sonnet 5.5 | 77.81% | 78.12% | no change |
| **Gemma 4 12B** | **73.50%** | **78.56%** | **+5.1 points, p = 1.7e-12** |

Gemma 4 has the largest gain of any model, and ends level with GPT (78.88%) and Sonnet (78.12%), whose bare-label baselines were already higher: **the written rule lifts Gemma 4 from the middle of the field to the top**. It is also the opposite of its predecessor: the same definition cost Gemma 3 (4B) 22 points. On counting, Gemma 4's density-definition Experiment A MAE (144.78) is the lowest of all models (GPT 169.95, Sonnet 232.80, Haiku 278.39, Gemma 3 326.50, Qwen 694.18).

## 6. Caveats

Greedy, one run; a single prompt wording for the definition (the same one for all models); the definition's effect on the other models used different serving stacks (APIs vs vLLM).
