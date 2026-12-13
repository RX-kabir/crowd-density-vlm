# Claude Haiku 5.5 — 5-Shot: Findings & Comparison (Experiment A vs. B)

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. Claude is not deterministic: of 20 unchanged images re-asked as a check in this condition, 10 returned the same count. GPT-6.1 Terra's changed images were re-asked in the same way, and its B figures quoted here are the new ones.

**Status:** Both 5-shot experiments complete on the full 1600-image JHU-CROWD++ test set. Both use the same five labelled support examples per test image; Experiment B differs from A only by the extra line giving the YOLO-predicted count (identical wording to the other models' 5-shot B prompts). `claude-haiku-5-5`, Anthropic Messages API, adaptive thinking, effort **medium**, images resized to 512 px, Message Batches API. Sampling parameters cannot be set on this model, so each condition is a single non-deterministic run. Per-experiment detail: `Haiku_ExperimentA_Findings.md` and `Haiku_ExperimentB_Findings.md`.

---

## 1. Headline Results

**Counting**

| Metric | Experiment A (no YOLO) | Experiment B (with YOLO) |
|---|---|---|
| MAE | 341.74 | **210.94** |
| RMSE | 2024.21 | **1096.75** |
| MAPE | 91.64% | **42.73%** |
| Valid predictions | 1600 / 1600 | 1600 / 1600 |

**Density classification**

| Metric | Experiment A | Experiment B |
|---|---|---|
| Accuracy | **74.69%** | 71.38% |
| Precision | 75.87% | 76.35% |
| Recall | **74.69%** | 71.38% |
| F1-score | **73.41%** | 72.46% |

**Correlation with ground truth**

| | Pearson r | Spearman ρ |
|---|---|---|
| Experiment A | 0.520 | 0.871 |
| Experiment B | 0.521 | 0.879 |

The YOLO count improves counting substantially — MAE −38.3%, RMSE −45.8%, MAPE −53.4% — and slightly raises the rank correlation, but it **lowers density accuracy by 3.3 points**. For GPT-6.1 Terra the same comparison was +0.2% MAE and no change in density; Claude gains much more from the extra number.

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98%): Experiment B beats it on MAE (narrowly) and MAPE but not on RMSE. Experiment A was worse than the baseline on all three metrics. In a paired comparison of absolute error, B is closer to the truth than YOLO on 1087 images (YOLO: 288; ties: 225) whereas A is closer on 776 and YOLO on 784.

**Effect of the YOLO count in 5-shot, all models (A → B)**

| Model | MAE (A → B) | Density accuracy (A → B) |
|---|---|---|
| Qwen2.5-VL-3B | 404.15 → 243.58 | 67.5% → 58.1% |
| LLaVA-Interleave-0.5B | 503.34 → 307.23 | 48.0% → 38.9% |
| Gemma 3 (4B) | 264.87 → 228.92 | 69.0% → 66.6% |
| GPT-6.1 Terra | 140.21 → 140.53 | 77.8% → 77.8% |
| **Claude Haiku 5.5** | 341.74 → **210.94** | 74.7% → **71.4%** |

---

## 2. Statistical Significance

Paired comparison of absolute error on all 1600 images: **Wilcoxon signed-rank W = 443,670, p = 2.9×10⁻¹⁶; paired t-test t = −3.39, p = 7.2×10⁻⁴.** B has the lower error on 888 images, A on 641, with 71 ties. The counting improvement is significant on both tests, though the t-test is far less extreme than the rank test — the shift is broad across many images and the largest errors move less than the typical ones.

Density change (accuracy 74.69% → 71.38%): 272 density predictions changed between the two conditions, **100 from wrong to right and 153 from right to wrong** — exact McNemar p = 0.001. The decline is statistically significant (as always, within the limits of a non-deterministic model).

---

## 3. Where the Change Comes From

**By ground-truth count**

| True count | n | MAE — A | MAE — B | Mean bias — A | Mean bias — B | YOLO's own bias |
|---|---|---|---|---|---|---|
| 0–10 | 58 | 7.9 | **3.8** | +7.6 | +3.1 | −1.5 |
| 11–50 | 378 | 23.4 | **8.3** | +20.8 | −1.9 | −11.4 |
| 51–100 | 301 | 64.5 | **26.8** | +56.1 | −6.4 | −33.2 |
| 101–500 | 625 | 200.2 | **101.4** | +150.0 | −40.6 | −120.1 |
| 501–1,000 | 126 | 819.9 | **455.7** | +561.6 | −141.3 | −425.8 |
| 1,001+ | 112 | 2,585.7 | **1,833.1** | +1,359.4 | −734.7 | −1,914.6 |

Unlike in the GPT 5-shot comparison (where the YOLO count helped only up to about 500 people), Claude's error falls in **every** count band: the systematic, size-growing over-count of Experiment A (+1,359 above 1,000 people) is replaced by a milder under-count (−735), pulled toward YOLO's own (much larger) under-count. Mean signed error over all images changes from **+213.7 to −80.0**; over-counts fall from 1095 to 358, under-counts rise from 462 to 1174 (exact: 43 → 68); the median absolute error falls from 47.0 to 28.0 and the share of predictions within ±10% of the truth rises from 15.4% to 19.6%.

**By density class** (MAE / RMSE / mean bias)

| Density | n | Exp. A | Exp. B |
|---|---|---|---|
| Low (0) | 222 | 22.5 / 116.1 / −10.0 | 17.8 / 61.1 / −10.3 |
| Medium (1) | 315 | 69.5 / 268.4 / −1.6 | 60.3 / 183.4 / −56.2 |
| High (2) | 1063 | 489.1 / 2478.5 / +324.2 | 295.9 / 1341.6 / −101.5 |

The improvement is largest on the High stratum (MAE 489 → 296, RMSE 2,479 → 1,342); Medium scenes acquire a negative bias (−56.2) they did not have.

**Mechanism: partial engagement with the YOLO count**

- 208 of 1600 B predictions (13.0%) exactly match the YOLO count and 90.9% are at or above it; the typical answer is 1.20× the YOLO count. The model treats the number as a floor to be revised upward.
- B's answer is closer to the YOLO count than A's in 93.4% of images; 96.4% of count predictions differ from A's.
- **When the YOLO count is at least 75% of the true count (438 images):** echo rate 25.6%, MAE falls from 102.4 (A) to 22.9 (B); YOLO itself has 17.5.
- **When it is below 25% of the true count (372 images):** echo rate 5.4%, MAE falls from 837.9 to 628.1 — below YOLO's own 675.6.
- **The images first cut at 300:** for 133 images the YOLO count rose above 300 once the limit was removed. On those B has an MAE of 559.0 against 1135.3 for A and 591.6 for YOLO; B answers above 300 in 97.7% of them. They carry 22.0% of B's total absolute error.
- **Stock numbers:** the Experiment A default answer of 1200 (70 times) disappears in B (multiples of 100: 15.9% → 3.3%); the answer 412 persists (73 → 66 times).

---

## 4. Density: the YOLO Count Does Not Help — and Slightly Hurts

| Density | Recall — A | Recall — B |
|---|---|---|
| Low | 31.5% | **39.6%** |
| Medium | 45.4% | **60.0%** |
| High | **92.4%** | 81.4% |

Predicted-class shares: A — Low 5.1%, Medium 22.2%, High 72.7%; B — 7.1%, 31.1%, 61.8% (truth: 13.9% / 19.7% / 66.4%). Medium images called High fall from 163 to 109, and Low called Medium from 134 to 120 — but High images called Medium rise from 78 to 189. The YOLO count is a statement about scale, not about where the dataset draws the class boundaries; here it appears to push some dense scenes toward lower classes. The 300 limit was not the cause: with the uncapped counts the number of High images called Medium is practically the same (189, against 190 before). Recall on the two sparser classes improves, on the largest class it falls, and overall accuracy drops by 3.3 points.

---

## 5. Worst-Case Examples

| test_filename | true | YOLO | A prediction | B prediction |
|---|---|---|---|---|
| 212 | 9,059 | 1 | 50,000 | **45,000** |
| 3015 | 895 | 11 | 15,000 | 11,000 |
| 814 | 8,994 | 6 | 610 | 38 |
| 1510 | 3,641 | 41 | **60,000** | 41 |
| 2542 | 4,113 | 853 | 25,000 | 853 |
| 2203 | 4,622 | 201 | 4,000 | 487 |

Two of the placeholder-style over-counts of Experiment A (60,000 on image 1510 and 25,000 on 2542) are removed, although both images are now answered with the YOLO count itself (41 and 853), far below the truth; the largest prediction falls from 60,000 to 45,000, and the 10 worst predictions' share of the total error from 33% to 25% — but the most extreme case (image 212, YOLO count 1) remains, and the images with absurdly low YOLO counts (3015, 814) are still wrong in either direction. **Image 3411** (true 105; YOLO 110) is answered 100 in A and 110 in B: the 21,482 anomaly does not occur.

---

## 6. Reliability, Thinking and Cost

| | Experiment A | Experiment B |
|---|---|---|
| Responses `end_turn` / parsed (count and density) | 1600 / 1600 | 1600 / 1600 |
| Truncated / refused / API errors | 0 / 0 / 0 | 0 / 0 / 0 |
| Requests with more than a bare answer (output > 15 tokens) | 91 (5.7%) | 167 (10.4%) |
| Mean output tokens / request | 25.7 | 41.6 |
| Mean input tokens / request | 1,858 | 1,897 |
| Cost at Batch prices ($0.05 / $0.25 per million tokens; Anthropic's published rates, verify) | ≈ $0.16 | ≈ $0.17 |

Reliability is perfect in both. The model answers directly on nearly nine requests in ten in both conditions; the YOLO line roughly doubles the share of requests with visible extra output. (Thinking text is not returned, and the API does not report thinking tokens separately, so this is inferred from output length.)

---

## 7. Against GPT-6.1 Terra, 5-Shot Experiment B

Same prompt, same images (paired comparison): GPT's MAE is 140.53 against Claude's 210.94; GPT's absolute error is lower on 971 images, Claude's on 468 (161 ties; Wilcoxon p = 1×10⁻⁴⁴). On density, GPT alone is right on 210 images and Claude alone on 107 (McNemar p = 8×10⁻⁹). GPT echoes the YOLO count more often (21.0% vs 13.0%). Claude's total cost for the experiment is about 17 cents against GPT's $2.30.

---

## 8. Interpretation

For Claude Haiku 5.5 the YOLO count is a **scale correction that works**: it removes most of the over-count that dominates Experiment A, shrinks the worst errors, and lifts counting from worse-than-baseline (MAE 341.74) to better-than-baseline on MAE and MAPE (210.94, 42.73%) — a much larger benefit than GPT-6.1 Terra gets with five examples, because Claude's examples alone leave far more of the scale error uncorrected (a systematic over-count of +214 per image, against GPT's +52). The model uses the number selectively (it adopts credible counts, revises implausibly low ones upward) rather than copying it. The price is on the density side: the number carries no information about class boundaries and seems to bias the density label downward for dense scenes (High recall 92.4% → 81.4%), so accuracy falls by 3.3 points. Counting error and density accuracy therefore move in opposite directions. The direction matches that of every open-source model (Qwen, LLaVA and Gemma all improve their counting and lose density accuracy when given the YOLO count) but with a far smaller density loss than Qwen's or LLaVA's (−3.3 points against −9.4 and −9.1) and, unlike GPT-6.1 Terra's, with a clear counting gain.

---

## 9. Limitations

- Each condition is a single non-deterministic run; variance was not measured, so the 3.3-point density decline should be read with the model's own sampling noise in mind (the McNemar p-value does not include it).
- Only effort `medium` was tested; the model rarely produced visible extra output.
- The subset analyses use the ground truth to define groups; they describe behaviour and do not show an explicit rule.
- The 133 re-asked answers come from a later batch than the other 1,467. Of 20 unchanged images re-asked as a check, only 10 returned the same count, so a single changed answer cannot be put down to the new YOLO count alone.
- The repository copy of the B CSV had its YOLO column added after the run (see `Haiku_ExperimentB_Findings.md`).
- Token prices are Anthropic's published figures and should be re-checked before being quoted.

---

## 10. Status

5-shot experiments A and B are complete for Claude Haiku 5.5. The zero-shot and zero-shot density-definition experiments have not yet been run for this model.
