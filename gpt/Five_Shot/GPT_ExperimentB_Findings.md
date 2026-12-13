# GPT-6.1 Terra — 5-Shot Experiment B: Findings

> **Updated 14 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. GPT-6.1 Terra is not deterministic: of 20 unchanged images re-asked as a check in this condition, 5 returned the same count and 19 the same density.

**Status:** Complete on the full 1600-image JHU-CROWD++ test set. Five labelled support examples + the test image, plus a two-line statement giving the YOLO-predicted count for the test image (identical wording to the other models' 5-shot Experiment B). `gpt-6.1-terra`, OpenAI Responses API, reasoning effort **medium**, 512 px images, Batch API. `temperature` is not settable in reasoning mode, so this is a single non-deterministic run. The paired comparison with Experiment A is in `GPT_A_vs_B_Comparison.md`.

---

## 1. Headline Results

**Counting**

| Metric | Value |
|---|---|
| MAE | 140.53 |
| RMSE | 508.04 |
| MAPE | 29.74% |
| Valid predictions | 1600 / 1600 |

**Density classification**

| Metric | Value |
|---|---|
| Accuracy | 77.81% |
| Precision | 77.67% |
| Recall | 77.81% |
| F1-score | 77.52% |
| Valid predictions | 1600 / 1600 |

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98% on the same images): Experiment B beats it on all three metrics, and by a wide margin on MAPE (29.74% vs 48.98%). In a paired comparison of absolute error, B is closer to the truth than YOLO on 1070 images versus 185 for YOLO (345 ties; Wilcoxon p ≈ 8×10⁻¹²²).

**Against the open-source 5-shot Experiment B runs** (recomputed from the saved `*_experiment_B_evaluated.csv` files):

| Model | MAE | RMSE | MAPE | Density acc. | Density F1 | Pearson r | Spearman ρ | Exact YOLO echo |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 243.58 | 868.52 | 131.96% | 58.1% | 58.9% | 0.147 | 0.646 | 64.1% |
| LLaVA-Interleave-0.5B | 307.23 | 768.82 | 523.31% | 38.9% | 42.6% | 0.120 | 0.405 | 62.9% |
| Gemma 3 (4B) | 228.92 | 868.59 | 88.51% | 66.6% | 62.3% | 0.140 | 0.765 | 1.8% |
| **GPT-6.1 Terra** | **140.53** | **508.04** | **29.74%** | **77.8%** | **77.5%** | **0.734** | **0.937** | **21.0%** |

GPT's MAE is about 39% below Gemma 3's (228.92), the best of the three small open models' 5-shot B. Caveat: GPT-6.1 Terra differs from the open models in scale, architecture, API serving **and** in running with medium-effort reasoning enabled; this experiment cannot attribute the gap to any one of those factors.

---

## 2. Response Reliability: Perfect

| Check | Result |
|---|---|
| Responses with status `completed` | 1600 / 1600 |
| Truncated / incomplete responses | 0 |
| API errors | 0 |
| Count and density parsed | 1600 / 1600 each |
| Longest response | 23 characters |

Every response is exactly `Count: <n>` and `Density: <d>` (1561 with a single line break, 39 with a blank line — both parse correctly). No bracketed density words, no explanations and no placeholder strings, unlike LLaVA's 5-shot Experiment B. Cost at Batch prices ($1 / $5 per 1M tokens, 50% discount; third-party-reported): ≈ **$2.30** for the 1,600 answers used here, with a mean of 250 reasoning tokens (median 229) per request.

---

## 3. Where the Predicted Count Actually Comes From

| Source | n | % of 1600 | MAE | Bias |
|---|---|---|---|---|
| Echoes the YOLO count exactly | 336 | 21.0% | 148.8 | −147.4 |
| Within 10% of YOLO, not exact | 51 | 3.2% | 22.5 | — |
| More than 10% **above** YOLO | 1209 | 75.6% | 143.7 | −31.3 |
| More than 10% **below** YOLO | 4 | 0.3% | 1.0 | — |

**The answer is almost never below the YOLO count:** 1595 of 1600 predictions (99.7%) are equal to or above it, with a typical answer of **1.65× the YOLO count** (median ratio; quartiles 1.11× and 3.33×). As in the zero-shot run, the model treats the YOLO number as a floor to be revised upward, not as an answer to be copied.

**Only 21.0% are exact echoes** — far below Qwen (64.1%) and LLaVA (62.9%), above Gemma (1.8%). The echo rate is highest on Low images (26.6%; Medium 19.7%, High 20.2%). Echoed rows are not "easy": their mean absolute error is 148.8 (other rows: 138.3), because 83 of them are among the 133 images with more than 300 YOLO detections, where the count is still well below the truth (see below). Separately, 28 predictions (1.8%) match one of the five support counts, 24 of them not also a YOLO echo — no systematic copying of the support examples.

**How the model treats a plausible versus an implausible YOLO count** (groups are defined with the ground truth, which the model does not see — this describes behaviour, not a rule the model is known to follow):

| Subset | n | Exact echo of YOLO | MAE: B | MAE: A | MAE: YOLO itself |
|---|---|---|---|---|---|
| YOLO is at least 75% of the true count | 438 | **48.6%** | 20.2 | 34.1 | 17.5 |
| YOLO is below 25% of the true count | 372 | **4.0%** | 418.7 | 384.3 | 675.6 |

When the YOLO count is reasonable the model adopts it in nearly half the cases and its error falls; when the count is wildly low the model almost never copies it — but, unlike zero-shot, its error is worse than in Experiment A (418.7 vs 384.3).

**The images with more than 300 YOLO detections.** Uncapped, the YOLO counts run up to 1,378, and 133 images have more than 300 (median true count 759). These are the images that were asked again. GPT mostly takes the new number as it is:

| Images with more than 300 YOLO detections (n = 133) | |
|---|---|
| Predicts more than 300 | 100% |
| Echoes the YOLO count exactly | 62.4% (22.6% with the cut count) |
| MAE — Experiment B / Experiment A / YOLO itself | 438.3 / 371.2 / 591.6 |

The correct count did not help on these images. B's MAE was 409.2 with the cut count and is 438.3 now, and its mean under-count deepens from −214 to −315. The difference is not significant image by image: the new answer is closer to the truth on 76 of the 133 images and the old one on 56 (Wilcoxon p = 0.34), but the errors that grew are larger. These images carry 25.9% of B's total absolute error. Across the other 1,467 images the MAE is 113.5 for B, 119.3 for A and 190.5 for YOLO.

**Zero YOLO counts.** 26 images have a YOLO count of 0; GPT's median answer on these is 40.5 (maximum 4,338), MAE 456.7.

---

## 4. Density-Stratified Counting Error

| Density | n | MAE | RMSE | Bias |
|---|---|---|---|---|
| Low (0) | 222 | 21.7 | 165.7 | −17.9 |
| Medium (1) | 315 | 44.1 | 117.6 | −27.4 |
| High (2) | 1063 | 193.9 | 615.4 | −71.3 |

*(bias = mean signed error, predicted − ground truth; negative = under-counts.)*

By ground-truth count:

| True count | n | MAE | Mean bias |
|---|---|---|---|
| 0–10 | 58 | 1.5 | +1.0 |
| 11–50 | 378 | 8.2 | +3.3 |
| 51–100 | 301 | 21.9 | +8.4 |
| 101–500 | 625 | 64.8 | −14.3 |
| 501–1,000 | 126 | 294.8 | −84.5 |
| 1,001+ | 112 | 1,226.6 | −648.8 |

Counting is excellent on sparse scenes (MAE 1.5 on 0–10 people, 8.2 on 11–50) and degrades with crowd size; above 500 people the model under-counts, in the direction of YOLO's own bias (the YOLO count under-counts by 1,915 per image above 1,000). Overall: 618 over-counts, 908 under-counts, 74 exact; median absolute error 21.5; 28.4% of predictions within ±10% of the truth. Removing the 5 worst predictions lowers MAE from 140.53 to 123.50.

---

## 5. Density Classification

Always predicting "High" scores 66.44%; GPT's 77.81% (1245 / 1600) is clearly above it (binomial p ≈ 1.3×10⁻²³).

| Density | n | Recall |
|---|---|---|
| Low | 222 | 59.9% (133 / 222) |
| Medium | 315 | 47.9% (151 / 315) |
| High | 1063 | 90.4% (961 / 1063) |

Confusion matrix (rows = ground truth, columns = predicted):

| | Pred Low | Pred Medium | Pred High |
|---|---|---|---|
| **True Low** | 133 | 75 | 14 |
| **True Medium** | 26 | 151 | 138 |
| **True High** | 9 | 93 | 961 |

Predicted shares are Low 10.5% / Medium 19.9% / High 69.6% (truth: 13.9% / 19.7% / 66.4%) — close to the real class mix. The weakness is the Medium class: 138 of 315 Medium images (43.8%) are called High and 93 High images are called Medium. Open-source 5-shot B accuracies for reference: Qwen 57.9%, LLaVA 37.8%, Gemma 66.4%.

---

## 6. Correlation With Ground Truth

- **Pearson r = 0.734**
- **Spearman ρ = 0.937**

Both far exceed every open-source 5-shot B correlation (best: Pearson 0.147 for Qwen, Spearman 0.765 for Gemma). The Pearson/Spearman gap is narrow, i.e. the model is both a good ranker and a reasonable absolute estimator, with a handful of large outliers (Section 7).

---

## 7. Worst-Case Examples

| test_filename | true count | predicted | YOLO count | abs. error |
|---|---|---|---|---|
| 814 | 8,994 | **96** | 6 | 8,898 |
| 4159 | 6,210 | 12,000 | 55 | 5,790 |
| 1343 | 3,428 | 7,924 | 26 | 4,496 |
| 2203 | 4,622 | **201** | 201 | 4,421 |
| 1795 | 5,681 | 1,423 | 950 | 4,258 |
| 212 | 9,059 | 5,000 | 1 | 4,059 |

The largest error, image 814, is a clear case of following an absurdly low YOLO count (6) down to 96 for a crowd of 8,994. Image 2203 is an exact echo of the YOLO count (201) — in 5-shot Experiment A the same image was answered 18,472, the worst error of that run. The two over-shoots (4159, 1343) are on scenes where the YOLO count is far too low (55 and 26) and the model rejects it but lands too high. The largest prediction in the run is 12,000 (one above 10,000).

**Test image 3411 (true count 105)** — which produced the identical prediction 21,482 in eight Qwen and Gemma conditions — is answered **139** (YOLO count 110): the anomaly does not reproduce. **Image 3178** (true count 7,560, YOLO count 9), the failure case of zero-shot B (answered 14), is answered **7,500** here, so the model did not follow the tiny YOLO number this time.

---

## 8. Interpretation

With five labelled examples *and* a YOLO count, GPT-6.1 Terra has the lowest MAPE (29.74%) and the highest density accuracy (77.81%) of any 5-shot Experiment B run, correlation far above the open models, and perfect format reliability; Claude Sonnet 5.5, run later, has a slightly lower MAE (138.37 vs 140.53) and RMSE. It uses the YOLO number in the same way as in zero-shot — as a floor, revised upward (99.7% of answers at or above it, median 1.65×) rather than copied (21.0%) — and its gains are concentrated where the YOLO number is credible: sparse scenes (MAE 1.5 for 0–10 people) and images where YOLO is within a quarter of the truth. Where the YOLO number is wildly low (below 25% of the truth), or on the dense scenes with more than 300 detections, the added count does not help beyond what the five examples already give. The density classification is the same quality as Experiment A's (accuracy identical to the digit; see the comparison document), so the YOLO count adds scale information, not category information.

---

## 9. Limitations

- Single, non-deterministic run; variance between runs was not measured.
- The subset analysis in Section 3 uses the ground truth to define groups; it describes behaviour and does not show an explicit plausibility rule.
- The 133 replaced answers come from a second batch run later with the same settings; because the model is not deterministic, part of the old/new difference on those images is run-to-run variation.
- GPT differs from the open models in scale, architecture, serving and use of medium-effort reasoning.
- Token prices are third-party-reported and should be checked against OpenAI's pricing page.

---

## 10. Status

5-shot Experiment B is complete for GPT-6.1 Terra (see also `GPT_ExperimentA_Findings.md` and `GPT_A_vs_B_Comparison.md`). The zero-shot and density-definition experiments are complete too.
