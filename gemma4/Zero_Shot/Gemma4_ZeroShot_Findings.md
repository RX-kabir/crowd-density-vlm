# Gemma 4 12B — Zero-Shot, Experiments A and B (direct answers, full test set)

**Status:** Complete on the full 1,600-image test set, both experiments. No support images. `google/gemma-4-12B-it`, bf16, vLLM on a RunPod A100, **direct answer** (`THINKING = False`), **greedy**, at most 64 new tokens, 280 soft tokens per image. Prompt = the standard zero-shot prompt with the bare labels `0 = Low, 1 = Medium, 2 = High`. **A** = image only; **B** = image + the YOLO count. Chain-of-thought runs (400-image subset): [`../Chain_of_Thought/Gemma4_ChainOfThought_Findings.md`](../Chain_of_Thought/Gemma4_ChainOfThought_Findings.md).

Result files: `gemma4_experiment_{A,B}_zeroshot[_evaluated].csv`. Figures: `gemma4ZS_AB_fig1..4_*.png`.

Baselines: always-"High" 66.44%; YOLO MAE 223.84, RMSE 710.56, MAPE 48.98%.

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones.

---

## 1. Headline Results

| Metric | A (no YOLO count) | B (with YOLO count) |
|---|---|---|
| MAE | **142.88** | 181.89 |
| RMSE | **503.84** | 813.38 |
| MAPE | 46.26% | 46.71% |
| Median absolute error | 29.5 | 25.0 |
| Mean signed error | −74.0 | −31.9 |
| Density accuracy (95% bootstrap CI) | **73.50%** (71.4–75.6) | 72.81% (70.6–74.9) |
| Density precision / recall (weighted) | 72.24% / 73.50% | 70.82% / 72.81% |
| Density F1 (weighted) | **69.07%** | 67.95% |
| Recall Low / Medium / High | 27.5 / 21.0 / **98.7** | 24.3 / 19.0 / **98.9** |
| Pearson r / Spearman ρ | 0.779 / 0.950 | 0.668 / 0.935 |
| Valid predictions | 1600 / 1600 | 1600 / 1600 |

**Counting is the strong point, density classification the weak one.** A beats YOLO on all three count metrics (MAE 142.88 vs 223.84, RMSE 503.84 vs 710.56, MAPE 46.26% vs 48.98%) and has the **lowest zero-shot Experiment A MAE of any model in the project** (GPT 198.45, Claude Sonnet 252.51, Gemma 3 332.24, Claude Haiku 482.64, Qwen 725.92). B beats YOLO on MAE and MAPE but not RMSE.

Density accuracy is 7 points above the always-"High" baseline (one-sided binomial p < 1e-10 for both), but **almost all of that comes from the High class**: the model answers "High" for 83.6% of images (A) and 84.1% (B), while the truth is 66.4%.

## 2. Response Reliability: Perfect

All 3,200 responses finished normally, 100% parsed, 0 errors; longest answer 14 tokens. Mean prompt 407 (A) / 433 (B) tokens. The re-run Experiment B answers all parsed; their token counts and stop status were not recorded.

## 3. Density Classification: A "Predict High" Bias

Confusion matrices (rows = truth):

| A | Pred Low | Pred Medium | Pred High |   | B | Pred Low | Pred Medium | Pred High |
|---|---|---|---|---|---|---|---|---|
| **True Low** | 61 | 121 | 40 | | **True Low** | 54 | 126 | 42 |
| **True Medium** | 1 | 66 | 248 | | **True Medium** | 2 | 60 | 253 |
| **True High** | 0 | 14 | 1049 | | **True High** | 2 | 10 | 1051 |

Low crowds are called Medium (121 of 222) and Medium crowds are called High (248 of 315, 79%). Predicted distribution A: 62 / 201 / 1337 (Low / Medium / High); truth 222 / 315 / 1063. Without a definition of the classes the model reads "Medium" and "Low" as rarer than they are. The written definition fixes a large part of this (`../Zero_Shot_Density/`: +5.1 points accuracy, p = 1.7e-12), and so do five support examples (`../Five_Shot/`, Low/Medium recall 69/63%).

## 4. Experiment A vs B

| | A | B | Test |
|---|---|---|---|
| Density accuracy | 73.50% | 72.81% | McNemar 17 vs 6 images, p = 0.035 |
| MAE | 142.88 | 181.89 | Wilcoxon on |error| p = 0.17 (not significant) |
| Mean error, High class | −94.5 | −39.9 | |
| Median predicted / true on crowds > 1,000 | 0.62 | 0.66 | |

**The YOLO count does not improve Gemma 4.** Accuracy is slightly lower with it and the mean count error is higher, although the paired difference in absolute error is not significant (the mean is dominated by a few very large crowds, where B is slightly closer to the truth: ratio 0.66 vs 0.62). B has smaller negative bias (−32 vs −74) because YOLO's number corrects the undercount of the biggest crowds a little, but it adds error on Medium crowds (MAE 80.5 vs 53.0). The MAE by class (Low / Medium / High) is 20.6 / 53.0 / 195.1 for A and 19.6 / 80.5 / 245.8 for B.

## 5. Against Other Models (zero-shot, density accuracy / MAE)

| Model | Exp. A | Exp. B |
|---|---|---|
| Claude Sonnet 5.5 | 77.81% / 252.51 | 76.56% / 198.70 |
| GPT-6.1 Terra | 75.19% / 198.45 | 76.25% / 134.84 |
| **Gemma 4 12B** | **73.50% / 142.88** | **72.81% / 181.89** |
| Claude Haiku 5.5 | 71.62% / 482.64 | 70.31% / 220.62 |
| Qwen2.5-VL-3B | 66.75% / 725.92 | 65.81% / 248.52 |
| Gemma 3 (4B) | 64.69% / 332.24 | 64.62% / 222.54 |

Gemma 4 12B is the best open-weight model by a wide margin and is in the closed models' range on counting, but its density labels are behind Sonnet and GPT because of the "High" bias.

## 6. Caveats

Greedy, one run (run-to-run variance is on the roadmap). The 12B model is open-weight and was served with vLLM; the closed models were called through their APIs, so serving differences are not controlled.
