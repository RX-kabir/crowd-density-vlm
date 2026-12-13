# Gemma 4 12B — 5-Shot, Experiments A and B (direct answers, full test set)

**Status:** Complete on the full 1,600-image JHU-CROWD++ test set, both experiments. `google/gemma-4-12B-it`, bf16, vLLM on a RunPod A100, **direct answer** (`THINKING = False`), **greedy** decoding, at most 64 new tokens, 280 soft tokens per image, the same 5 support images + labels per test image as every other model (support images are given with their count and density). **Experiment A** = image only; **Experiment B** = image + the YOLO count in the prompt. Same prompts as the other models. Chain-of-thought runs on a 400-image subset are analysed separately: [`../Chain_of_Thought/Gemma4_ChainOfThought_Findings.md`](../Chain_of_Thought/Gemma4_ChainOfThought_Findings.md).

Result files: `gemma4_experiment_A[_evaluated].csv`, `gemma4_experiment_B[_evaluated].csv` (this folder). Figures: `gemma4AB_fig1..4_*.png`.

Baselines: always-"High" = 66.44% density accuracy; YOLO (count only) MAE 223.84, RMSE 710.56, MAPE 48.98%.

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones.

---

## 1. Headline Results

| Metric | A (no YOLO count) | B (with YOLO count) |
|---|---|---|
| MAE | **166.92** | 229.29 |
| RMSE | **612.04** | 1202.91 |
| MAPE | 67.40% | 59.68% |
| Median absolute error | 35.0 | 31.0 |
| Mean signed error (pred − true) | −36.8 | −121.8 |
| Density accuracy (95% bootstrap CI) | **76.50%** (74.3–78.5) | 73.69% (71.6–75.8) |
| Density precision / recall (weighted) | 79.88% / 76.50% | 79.22% / 73.69% |
| Density F1 (weighted) | **77.74%** | 75.42% |
| Recall Low / Medium / High | 68.9 / 62.5 / 82.2 | 61.3 / 68.3 / 77.9 |
| Pearson r / Spearman ρ | 0.654 / 0.910 | 0.364 / 0.849 |
| Valid predictions | 1600 / 1600 | 1600 / 1600 |

Both beat the always-"High" baseline by a wide margin (one-sided binomial p < 1e-10). **The YOLO count does not help Gemma 4 in the 5-shot setting; it hurts** (Section 4).

**Against YOLO:** A beats YOLO on MAE (166.92 vs 223.84) and RMSE (612.04 vs 710.56) but not MAPE (67.40% vs 48.98%). B is slightly worse than YOLO on MAE (229.29 vs 223.84) and worse on RMSE and MAPE.

**Against the other models (5-shot, Experiment A, density accuracy / MAE):** Claude Sonnet 77.94% / 149.97, GPT 77.81% / 140.21, **Gemma 4 76.50% / 166.92**, Claude Haiku 74.69% / 341.74, Gemma 3 (4B) 69.00% / 264.87, Qwen 67.50% / 404.15. Gemma 4 12B, a 12B open-weight model run locally, lands within 1.5 accuracy points of the two best closed models.

## 2. Response Reliability: Perfect

All 3,200 responses (both experiments) finished normally, 100% parsed, 0 errors; the longest answer is 14 tokens (mean 11.7). Mean prompt length 1,962 tokens (A) / 1,987 (B): six images × 280 tokens plus text. The re-run Experiment B answers all parsed; their token counts and stop status were not recorded.

## 3. Density Classification

Confusion matrices (rows = truth, columns = predicted):

| A | Pred Low | Pred Medium | Pred High |   | B | Pred Low | Pred Medium | Pred High |
|---|---|---|---|---|---|---|---|---|
| **True Low** | 153 | 64 | 5 | | **True Low** | 136 | 84 | 2 |
| **True Medium** | 42 | 197 | 76 | | **True Medium** | 26 | 215 | 74 |
| **True High** | 13 | 176 | 874 | | **True High** | 26 | 209 | 828 |

Predicted shares A: Low 13.0%, Medium 27.3%, High 59.7% (truth 13.9 / 19.7 / 66.4): **5-shot is the only condition where Gemma 4 does not collapse towards "High"** (zero-shot predicts High for 84%). The support examples teach the Low and Medium classes: recall Low/Medium is 69/63% here against 27/21% in the bare zero-shot prompt (`../Zero_Shot/`). The price is a slight over-use of Medium (437 predicted, 315 true) and a lower High recall (82% vs 99%).

## 4. Experiment A vs B: The YOLO Count Hurts

| | A | B | Test |
|---|---|---|---|
| Density accuracy | 76.50% | 73.69% | McNemar: 121 images right only in A, 76 only in B, p = 0.0017 |
| MAE | 166.92 | 229.29 | Wilcoxon on |error| p = 0.003 |
| Mean error on High-class images | −41.7 | −171.4 | |
| Median predicted / true on crowds > 1,000 (112 images) | 0.70 | 0.29 | |

On the 112 crowds of more than 1,000 people, the median Gemma 4 B prediction is **540 against a median true count of 1,558**, and 68% of those answers are within 10% of the YOLO count. The median YOLO count on these images is 296.5: even without the 300 limit the detector misses most of a very dense crowd, and in the 5-shot prompt Gemma 4 follows its number instead of its own estimate. In zero-shot B (`../Zero_Shot/`) the same crowds get a median of 1,142, so the anchoring is specific to the 5-shot prompt. With the earlier capped counts the median B answer here was 312 (ratio 0.23); fixing the limit moved it up but did not remove the anchoring.

## 5. Counting Error by Density Class (mean absolute error)

| Class | n | A | B | YOLO |
|---|---|---|---|---|
| Low | 222 | 21.0 | 28.2 | 34.5 |
| Medium | 315 | 61.8 | 85.5 | 81.3 |
| High | 1063 | 228.6 | 313.9 | 305.6 |

Most of the error is in High crowds, as for every model. Both experiments undercount on average (mean signed error −37 and −122).

## 6. Figures

`gemma4AB_fig1_scatter.png` (predicted vs true, log scale), `fig2_mae_by_density.png`, `fig3_confusion.png`, `fig4_bias_by_count.png`.

## 7. Caveats

Greedy decoding and a single run; vLLM batching can change the last digit of a few answers between runs (run-to-run variance is on the roadmap). The two experiments share all support images; B differs only by the YOLO line in the prompt.
