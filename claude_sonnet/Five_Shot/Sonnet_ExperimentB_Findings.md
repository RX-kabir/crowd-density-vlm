# Claude Sonnet 5.5 — 5-Shot Experiment B: Findings

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. Claude is not deterministic: of 20 unchanged images re-asked as a check in this condition, 6 returned the same count. GPT-6.1 Terra's changed images were re-asked in the same way, and its B figures quoted here are the new ones.

**Status:** Complete on the full 1600-image JHU-CROWD++ test set (5 labelled support examples + 1 test image + the YOLO-predicted count per prediction). The prompt is the 5-shot Experiment A prompt plus one line giving the YOLO count (identical wording to the other models' 5-shot B prompts). `claude-sonnet-5-5`, Anthropic Messages API (Message Batches), adaptive thinking, effort **medium** (set explicitly; the model's default is `high`), 512 px images. Sampling parameters cannot be set on this model, so this is a single non-deterministic run. The comparison with Experiment A is in `Sonnet_A_vs_B_Comparison.md`.

---

## 1. Headline Results

**Counting**

| Metric | Value |
|---|---|
| MAE | 138.37 |
| RMSE | 458.33 |
| MAPE | 65.30% |
| n (valid) | 1600 / 1600 |

**Density classification**

| Metric | Value |
|---|---|
| Accuracy | 77.44% |
| Precision | 79.34% |
| Recall | 77.44% |
| F1-score | 78.05% |

**Correlation:** Pearson r = 0.793, Spearman ρ = 0.941.

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98%): B beats it on MAE (−38%) and RMSE (−35%) but not on MAPE; in a paired comparison of absolute error B is closer to the truth on **1230 images**, YOLO on 332 (38 ties; Wilcoxon p = 3×10⁻¹⁰¹). The MAPE is inflated by one image (Section 6): without it, MAPE would be 34.1%.

**Against the other models' 5-shot Experiment B runs:**

| Model | MAE | RMSE | MAPE | Density acc. | Density F1 | Pearson r | Spearman ρ | Exact YOLO echo |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 243.58 | 868.52 | 131.96% | 58.1% | 58.9% | 0.147 | 0.646 | 64.1% |
| LLaVA-Interleave-0.5B | 307.23 | 768.82 | 523.31% | 38.9% | 42.6% | 0.120 | 0.405 | 62.9% |
| Gemma 3 (4B) | 228.92 | 868.59 | 88.51% | 66.6% | 62.3% | 0.140 | 0.765 | 1.8% |
| GPT-6.1 Terra | 140.53 | 508.04 | **29.74%** | **77.8%** | 77.5% | 0.734 | 0.937 | 21.0% |
| Claude Haiku 5.5 | 210.94 | 1096.75 | 42.73% | 71.4% | 72.5% | 0.521 | 0.879 | 13.0% |
| **Claude Sonnet 5.5** | **138.37** | **458.33** | 65.30% | 77.4% | **78.1%** | **0.790** | **0.942** | 1.5% |

Sonnet is first on MAE, RMSE, density F1, Pearson and Spearman, and a close second on density accuracy (0.4 points behind GPT). It is far behind GPT on MAPE (65.3% vs 29.7%). Caveat: Claude Sonnet 5.5 differs from the open models in scale, architecture and serving, and from GPT in running almost without thinking (Section 7).

---

## 2. Response Reliability: Perfect, With Nine Deviations

| Check | Result |
|---|---|
| Responses with stop reason `end_turn` | 1600 / 1600 |
| Truncated / refused / API errors | 0 / 0 / 0 |
| Count and density parsed | 1600 / 1600 each |

1591 responses are exactly `Count: <n>` and `Density: <d>`. **Nine responses (0.6%) begin with a visible one-by-one count of the people in the picture** (up to 658 characters) before ending with the two required lines; all parse correctly. They are the only responses of the 5-shot A *or* B run with any thinking-like output (Experiment A: none). All nine are small crowds (true count 7–17; YOLO count 6–23): the model counted them out, and its answers are within 0–2 people of the truth on eight of the nine (MAE 1.7). See Section 7.

---

## 3. Where the Predicted Count Actually Comes From

| Source | n | % of 1600 | MAE |
|---|---|---|---|
| Echoes the YOLO count exactly | 24 | 1.5% | 67.0 |
| Within 10% of YOLO, not exact | 222 | 13.9% | 53.6 |
| More than 10% **above** YOLO | 1321 | 82.6% | 155.6 |
| More than 10% **below** YOLO | 33 | 2.1% | 70.6 |

**Sonnet almost never copies the YOLO count** (1.5% exact echoes — Haiku 13.0%, GPT 21.0%, Qwen 64.1%, LLaVA 62.9%) but uses it as a floor: 95.2% of answers are at or above it, and the typical answer is **1.64× the YOLO count** (median ratio; quartiles 1.16× and 3.6×). Echoes occur on easy scenes (9.0% of Low-density images, 0.6% of Medium, 0.2% of High). B's answer is closer to the YOLO count than A's in 70% of images; 1329 of the 1600 count predictions (83%) differ from A's.

**The images the first YOLO run had cut at 300.** For 133 images the count shown to the model rose above 300 once the limit was removed (the highest is now 1,378). Sonnet answers above 300 in 98.5% of these cases and copies the YOLO count once; MAE is 380.4 for B, 443.1 for A and 591.6 for YOLO itself, while on the other 1,467 images the figures are 116.4 / 123.4 / 190.5. These images carry 22.9% of B's total absolute error.

**Zero YOLO counts.** On the 26 images with a YOLO count of zero the median answer is 43.5 (maximum 6,200), MAE 414.7.

| Subset | n | Echo rate | MAE — B | MAE — A | MAE — YOLO |
|---|---|---|---|---|---|
| YOLO ≥ 75% of the true count | 438 | 5.3% | 25.4 | 48.2 | 17.5 |
| YOLO < 25% of the true count | 372 | 0.0% | 378.0 | 373.3 | 675.6 |

When YOLO is close, Sonnet moves toward it (MAE 48.2 → 25.4, still above YOLO's own 17.5). When YOLO is far too low, Sonnet **does not use it at all** — MAE is about the same with and without the number (378.0 vs 373.3), a little over half of YOLO's 675.6: its own estimate of these dense scenes was already better than the detector's.

---

## 4. Density: Unchanged by the YOLO Count

| Density | n | Recall |
|---|---|---|
| Low | 222 | 60.8% (135) |
| Medium | 315 | 58.4% (184) |
| High | 1063 | 86.5% (920) |

Confusion matrix (rows = truth, columns = prediction): Low [135, 80, 7]; Medium [22, 184, 109]; High [10, 133, 920]. Predicted shares are Low 10.4%, Medium 24.8%, High 64.8% (truth: 13.9% / 19.7% / 66.4%). Accuracy of 77.44% (1239 / 1600) is far above the always-"High" baseline of 66.44% (binomial p = 4×10⁻²²); 196 predictions are denser than the truth and 165 sparser. As in A, Low and Medium recall are the best of any model, and High recall (86.5%) the lowest of the closed models.

---

## 5. Density-Stratified Counting Error

| Density | n | MAE | RMSE | Bias |
|---|---|---|---|---|
| Low (0) | 222 | 16.9 | 84.4 | −9.1 |
| Medium (1) | 315 | 44.7 | 115.2 | −29.5 |
| High (2) | 1063 | 191.5 | 557.5 | −19.4 |

By ground-truth count — MAE / mean bias: 0–10: 44.7 / +44.5; 11–50: 7.5 / +2.3; 51–100: 25.7 / +6.0; 101–500: 84.8 / +3.0; 501–1,000: 348.8 / +48.0; above 1,000: 993.5 / −402.2. Predictions lean slightly low (603 over-counts, 913 under-counts, 84 exact; mean signed error −19.9), the median absolute error is 22.0 and 28.2% of predictions are within ±10% of the truth (GPT 5-shot A: 27.2%). Removing the 5 worst predictions lowers MAE from 138.37 to 122.42; the 10 worst account for 19.0% of the total absolute error. The 0–10 band's MAE of 44.7 is a single image (2269, below): its median absolute error is 0.

---

## 6. Worst-Case Examples

| test_filename | true count | predicted | YOLO count | error |
|---|---|---|---|---|
| 814 | 8,994 | 1,200 | 6 | −7,794 |
| 4304 | 839 | 6,200 | 0 | +5,361 |
| 2203 | 4,622 | 9,000 | 201 | +4,378 |
| 3539 | 6,757 | 2,400 | 831 | −4,357 |
| 1795 | 5,681 | 1,450 | 950 | −4,231 |
| 4056 | 6,660 | 3,200 | 10 | −3,460 |
| 3178 | 7,560 | 4,200 | 9 | −3,360 |
| 2269 | 5 | **2,500** | 1 | +2,495 |

Two of the over-counts, images 4304 and 2269, are scenes with a YOLO count of 0 or 1 where the model rejects the number and then answers with a large figure. Image 2269 (true count 5) is the biggest outlier in proportional terms: it alone adds 31 points to MAPE (65.30% → 34.1% without it); in Experiment A it was answered 1,500. The largest errors in absolute terms are under-counts of very large crowds. Only **one** prediction exceeds 10,000 (image 212: 12,000 for a true 9,059, YOLO count 1; in A: 14,500); the maximum prediction in the run is 12,000.

**Test image 3411 (true 105; YOLO 110)** — the source of the identical prediction 21,482 in eight Qwen and Gemma conditions — is answered **118** (A: 112); the anomaly does not reproduce.

**Stock answers.** The most frequent values are 45 (70 times), 150 (65), 120 and 85 (58 each), 230 (55) and 38 (49). 51.3% of predictions are multiples of 10 (truth: 10.4%) and 6.4% multiples of 100 (truth 0.9%; Haiku B: 3.3%); of the 118 predictions of 1,000 or more, 61 are multiples of 100. 18 predictions (1.1%) equal one of the five support counts.

---

## 7. Reasoning and Cost

| Quantity | Value |
|---|---|
| Requests with more than a bare answer (output > 15 tokens) | **9 of 1600 (0.6%)** (A: 0) |
| Mean / median / max output tokens | 14.1 / 13 / 281 |
| Mean input tokens / request | 1,897 |
| Total input / output tokens | 3,034,558 / 22,510 |
| Cost at Batch prices ($1 / $5 per 1M tokens; Anthropic's published rates, to be verified) | ≈ **$3.15** (A: $3.08) |

At medium effort Sonnet answers directly on 99.4% of requests, as in A. The nine exceptions are the small-crowd images described in Section 2: on the images with a YOLO count of 17 or less only nine triggered counting out loud, and the YOLO line is the only difference from A, where none did. Their MAE is 1.7 against 139.1 for the rest; their density accuracy (55.6%) is lower, as the labels on small scenes are hard to predict (several are labelled Low but called Medium).

---

## 8. Interpretation

With the YOLO count Claude Sonnet 5.5 keeps what it already did well without it and adds a small gain: it uses the number as a lower bound, hardly ever copies it (1.5% echoes), takes it into account where it is close to the truth (MAE on those images 48.2 → 25.4) and ignores it where it is far too low — the opposite of the copy strategy of Qwen and LLaVA. The result is the best MAE (138.37, 1.5% below GPT-6.1 Terra's) and RMSE (458.33) of any 5-shot run, the best density F1 and correlations, at one answer line per request. The one metric on which it lags GPT clearly is MAPE (65.3% vs 30.0%), and it is a one-image problem (2269) plus a slight bias on very small scenes. The YOLO count does not change density classification. Compared with Claude Haiku 5.5, which gained more than a third of its MAE from the same line, the benefit for Sonnet is small (−7.7%) because its examples-only answers were already close to the truth (see `Sonnet_A_vs_B_Comparison.md`).

---

## 9. Limitations

- One run, not deterministic; run-to-run variation was not measured, so small differences (e.g. against GPT) are not meaningful.
- Only effort `medium` was tested; at that setting thinking is practically absent.
- The subset analyses use the ground truth to define groups; they describe behaviour and do not show an explicit rule.
- The 133 re-asked answers come from a later batch than the other 1,467. Of 20 unchanged images re-asked as a check, only 6 returned the same count, so a single changed answer cannot be put down to the new YOLO count alone.
- Token prices are Anthropic's published figures and should be re-checked before being quoted.

---

## 10. Status

5-shot experiments A and B are complete for Claude Sonnet 5.5. The zero-shot and density-definition conditions have not yet been run.
