# GPT-6.1 Terra — 5-Shot: Findings & Comparison (Experiment A vs. B)

> **Updated 14 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. GPT-6.1 Terra is not deterministic: of 20 unchanged images re-asked as a check in this condition, 5 returned the same count and 19 the same density.

**Status:** Both 5-shot experiments complete on the full 1600-image JHU-CROWD++ test set. Both use the same five labelled support examples per test image; Experiment B differs from A only by the extra line giving the YOLO-predicted count (identical wording to the Qwen, LLaVA and Gemma 5-shot B prompts). `gpt-6.1-terra`, OpenAI Responses API, reasoning effort **medium**, images resized to 512 px, run through the Batch API. `temperature` is not settable in reasoning mode, so each condition is a single non-deterministic run. Per-experiment detail: `GPT_ExperimentA_Findings.md` and `GPT_ExperimentB_Findings.md`.

---

## 1. Headline Results

**Counting**

| Metric | Experiment A (no YOLO) | Experiment B (with YOLO) |
|---|---|---|
| MAE | **140.21** | 140.53 |
| RMSE | 599.80 | **508.04** |
| MAPE | 50.17% | **29.74%** |
| Valid predictions | 1600 / 1600 | 1600 / 1600 |

**Density classification**

| Metric | Experiment A | Experiment B |
|---|---|---|
| Accuracy | 77.81% | 77.81% |
| Precision | 77.24% | 77.67% |
| Recall | 77.81% | 77.81% |
| F1-score | 77.25% | 77.52% |

**Correlation with ground truth**

| | Pearson r | Spearman ρ |
|---|---|---|
| Experiment A | **0.774** | **0.956** |
| Experiment B | 0.734 | 0.937 |

The YOLO count leaves mean absolute error unchanged (+0.2%), cuts RMSE by 15.3% and MAPE by 41%, leaves density accuracy unchanged to the digit, and slightly lowers both correlations. This is a much smaller effect than in zero-shot, where the YOLO count cut MAE by 32.1% (198.45 → 134.84).

**All four GPT conditions so far**

| Condition | MAE | RMSE | MAPE | Density acc. | Density F1 |
|---|---|---|---|---|---|
| Zero-shot A | 198.45 | 773.75 | 54.86% | 75.19% | 71.00% |
| Zero-shot B | **134.84** | **494.32** | 45.43% | 76.25% | 72.77% |
| 5-shot A | 140.21 | 599.80 | 50.17% | **77.81%** | 77.25% |
| 5-shot B | 140.53 | 508.04 | **29.74%** | **77.81%** | **77.52%** |

Zero-shot B has the lowest MAE and RMSE; 5-shot B has the lowest MAPE by a wide margin and, together with 5-shot A, the best density scores. With the YOLO count already in the prompt, five labelled examples add little to counting error but sharply improve MAPE and density labelling.

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98%): Experiment B beats it on all three metrics. Experiment A beats it on MAE and RMSE but, narrowly, not on MAPE (50.17%); zero-shot A beat it on MAE only. In a paired comparison of absolute error, B is closer to the truth than YOLO on 1070 images (YOLO: 185; ties: 345) and A is closer on 1068 (YOLO: 472).

---

## 2. Statistical Significance

Paired comparison of absolute error on all 1600 images: **Wilcoxon signed-rank W = 498,745, p = 0.016; paired t-test t = −0.03, p = 0.97.** B has the lower error on 800 images, A on 666, with 134 ties. There is therefore **no MAE gain**: B is closer on more images, but its mean error is very slightly higher (140.53 vs 140.21), and the mean-based test shows nothing (GPT zero-shot, by contrast: Wilcoxon p = 3×10⁻²⁸).

Density change (accuracy 77.81% in both): 75 density predictions changed between conditions, **33 from wrong to right and 33 from right to wrong** — an exact tie; McNemar p = 1.0.

The RMSE and MAPE changes are descriptive: they were not tested separately. Both are driven by specific subsets of images (Section 3), not by a broad shift.

---

## 3. Where the Change Comes From

**By ground-truth count: the gain is on sparse scenes, the loss on dense ones**

| True count | n | MAE — A | MAE — B | Mean bias — A | Mean bias — B | YOLO's own bias |
|---|---|---|---|---|---|---|
| 0–10 | 58 | 20.1 | **1.5** | +19.8 | +1.0 | −1.5 |
| 11–50 | 378 | 10.8 | **8.2** | +7.9 | +3.3 | −11.4 |
| 51–100 | 301 | 30.3 | **21.9** | +25.2 | +8.4 | −33.2 |
| 101–500 | 625 | 77.6 | **64.8** | +43.8 | −14.3 | −120.1 |
| 501–1,000 | 126 | **275.6** | 294.8 | +107.6 | −84.5 | −425.8 |
| 1,001+ | 112 | **1,131.4** | 1,226.6 | +269.8 | −648.8 | −1,914.6 |

On scenes of up to 500 people the YOLO count tightens the estimate (the YOLO count is accurate there, and the five examples alone leave a small positive bias). Above 500 people, B is slightly *worse* than A: the +270 over-count of A on the densest scenes is replaced by a −649 under-count, pulled towards YOLO's own severe under-count (−1,915 on those scenes). Because most of the 1600 images are sparse or moderate, the MAPE (which weights errors relative to the true count) falls sharply; the MAE (dominated by the densest scenes) does not move; and the RMSE falls because the A over-shoots on dense images (up to 18,472 for image 2203) are removed.

**By density class** (MAE / RMSE / mean bias)

| Density | n | Exp. A | Exp. B |
|---|---|---|---|
| Low (0) | 222 | 18.8 / 147.0 / −12.6 | 21.7 / 165.7 / −17.9 |
| Medium (1) | 315 | 40.4 / 99.7 / −2.6 | 44.1 / 117.6 / −27.4 |
| High (2) | 1063 | 195.1 / 730.8 / +81.4 | 193.9 / 615.4 / −71.3 |

Only the High stratum improves (RMSE 730.8 → 615.4); Low and Medium get marginally worse in MAE and RMSE, with a more negative bias — a pull toward YOLO's under-counting. The mean signed error over all images flips from **+51.8 (A) to −55.2 (B)**: over-counts fall from 1010 to 618 and under-counts rise from 510 to 908 (exact: 80 → 74). The median absolute error falls from 28 to 21.5; the share of predictions within ±10% of the truth rises slightly (27.2% → 28.4%).

**Mechanism: partial engagement with the YOLO count**

- 336 of 1600 B predictions (21.0%) exactly match the YOLO count; 99.7% are at or above it, and the typical answer is 1.65× the YOLO count. The model uses the YOLO number as a floor to be revised upward.
- B's answer is closer to the YOLO count than A's own answer in 85.6% of images, and 92.7% of count predictions differ from A's.
- **When the YOLO count is at least 75% of the true count (438 images):** echo rate 48.6%, MAE falls from 34.1 (A) to 20.2 (B); YOLO itself has 17.5.
- **When the YOLO count is below 25% of the true count (372 images):** echo rate 4.0%, and MAE gets worse — 384.3 (A) vs 418.7 (B), against 675.6 for YOLO. In zero-shot the corresponding figures were 565 → 397; with five labelled examples the model already estimates those scenes better without the YOLO number.
- **More than 300 YOLO detections (133 images, median true count 759):** GPT copies the YOLO number on 62.4% of them (22.6% when the count was cut at 300), and B is worse than A (MAE 438.3 vs 371.2; YOLO: 591.6). These images carry 25.9% of B's total absolute error.

---

## 4. Density: No Change

| Density | Recall — A | Recall — B |
|---|---|---|
| Low | 60.4% | 59.9% |
| Medium | 44.4% | 47.9% |
| High | 91.3% | 90.4% |

Predicted-class shares: A — Low 10.4%, Medium 18.6%, High 71.0%; B — 10.5%, 19.9%, 69.6% (truth: 13.9% / 19.7% / 66.4%). Medium images called High: 150 (A) vs 138 (B); Low images called Medium: 73 vs 75. The YOLO count is a statement about scale, not about where the dataset draws the Low / Medium / High boundary; the five labelled examples already supply that, so it adds nothing here. The accuracy tie, the 33 / 33 swap and McNemar p = 1.0 all point the same way.

---

## 5. Worst-Case Examples and Image 3411

| test_filename | true | YOLO | A prediction | B prediction |
|---|---|---|---|---|
| 814 | 8,994 | 6 | 142 | **96** |
| 4159 | 6,210 | 55 | 10,542 | 12,000 |
| 1343 | 3,428 | 26 | 12,276 | 7,924 |
| 2203 | 4,622 | 201 | **18,472** | 201 |
| 3015 | 895 | 11 | 5,400 | 3,562 |

Image 814 is an under-count in both conditions (and an 18,000 over-count in zero-shot A); image 2203, A's worst error, is fixed by B, which adopts the YOLO count. For images with an absurdly low YOLO count (4159, 1343, 3015) the model rejects it in both conditions but still lands too high. **Image 3411** (true 105, YOLO 110) is answered 134 in A and 139 in B: the 21,482 anomaly seen in eight Qwen and Gemma conditions does not reproduce, as in GPT zero-shot. The largest prediction is 18,472 in A and 12,000 in B (three predictions above 10,000 in A, one in B).

---

## 6. Reliability, Reasoning and Cost

| | Experiment A | Experiment B |
|---|---|---|
| Responses `completed` / parsed (count and density) | 1600 / 1600 | 1600 / 1600 |
| Incomplete / API errors | 0 / 0 | 0 / 0 |
| Mean reasoning tokens per request | 335 | **250** |
| Mean input tokens per request | 1,525 | 1,549 |
| Actual cost at Batch prices ($1 / $5 per 1M tokens, 50% discount; third-party-reported) | ≈ $2.62 | ≈ $2.30 |

Reliability is perfect in both. The model reasons less when given the YOLO count (paired Wilcoxon on reasoning tokens p ≈ 3×10⁻⁵⁹), as in zero-shot — consistent with the count acting as a shortcut for part of the estimate — but here without a corresponding gain in MAE.

---

## 7. Interpretation

In zero-shot the YOLO count was a large help to GPT: it corrected a systematic over-estimate of crowd size. With five labelled examples that over-estimate is already mostly gone (A's bias falls from +162.5 per image in zero-shot to +51.8), so the YOLO count has little left to correct. What it adds in 5-shot is two modest things: (1) accurate counts on sparse and moderate scenes, where YOLO is reliable (MAPE 50.17% → 29.74%, MAE on 0–10 people 20.1 → 1.5), and (2) removal of the largest A over-shoots (RMSE −15.3%). It takes away accuracy on the densest scenes, where the model now leans towards YOLO's under-counting. Net effect on mean absolute error: none (+0.2%), on density accuracy: none.

So the benefit of an auxiliary count is **condition-dependent**: large when the model has no calibration of its own (zero-shot, −32.1% MAE), absent in MAE when five labelled examples already provide it (5-shot, +0.2%). This is a different outcome from LLaVA and Qwen (whose gains were large in both prompting conditions, largely through copying the YOLO number) and similar in spirit to Gemma's marginal 5-shot gain — although GPT's reason is not low engagement with the YOLO count (21.0% exact echo, 99.7% at or above it) but that the count carries little information beyond what the examples supply.

---

## 8. Limitations

- Each condition is a single, non-deterministic run (no temperature control in reasoning mode); run-to-run variance was not measured, so small differences (such as the Wilcoxon p = 0.016 with no difference in means) should be treated cautiously.
- The subset analyses use the ground truth to define groups; they describe behaviour and do not show an explicit rule.
- The 133 replaced B answers come from a second batch run later with the same settings, so part of the old/new difference on those images is run-to-run variation.
- GPT differs from the open models in scale, architecture, serving and use of medium-effort reasoning; the comparison cannot attribute differences to any single factor.
- Token prices are third-party-reported and should be checked against OpenAI's pricing page.

---

## 9. Status

**5-shot experiments A and B are complete for GPT-6.1 Terra**, and the zero-shot and density-definition experiments are complete too.
