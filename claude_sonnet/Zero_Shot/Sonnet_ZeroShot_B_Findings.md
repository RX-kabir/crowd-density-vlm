# Claude Sonnet 5.5 — Zero-Shot Experiment B: Findings

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. Claude is not deterministic: of 20 unchanged images re-asked as a check in this condition, 7 returned the same count. GPT-6.1 Terra's changed images were re-asked in the same way, and its B figures quoted here are the new ones.

**Status:** Complete on the full 1600-image JHU-CROWD++ test set. No support examples. Same zero-shot prompt as Experiment A, with one addition: a two-line statement giving the YOLO-predicted count for the test image (identical wording to the other models' zero-shot Experiment B). `claude-sonnet-5-5`, Anthropic Messages API (Message Batches), adaptive thinking, effort **medium** (set explicitly; the model's default is `high`), 512 px images. Sampling parameters cannot be set on this model, so this is a single non-deterministic run.

---

## 1. Headline Results

**Counting**

| Metric | Value |
|---|---|
| MAE | 198.70 |
| RMSE | 1232.68 |
| MAPE | 35.97% |
| Valid predictions | 1600 / 1600 |

**Density classification**

| Metric | Value |
|---|---|
| Accuracy | 76.56% |
| Precision | 83.87% |
| Recall | 76.56% |
| F1-score | 77.36% |
| Valid predictions | 1600 / 1600 |

**Correlation:** Pearson r = 0.753, Spearman ρ = 0.946.

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98%): B beats it on MAE (−11%) and MAPE (35.97% vs 48.98%) but **not on RMSE** (1232.68). In a paired comparison of absolute error B is closer to the truth than YOLO on **1259 images**, YOLO on 304 (37 ties; Wilcoxon p = 2×10⁻¹⁰⁶). Against Experiment A (MAE 252.51) counting error is 21.3% lower; the full comparison is in `Sonnet_ZeroShot_A_vs_B_Comparison.md`.

**Against the other zero-shot Experiment B runs:**

| Model | MAE | RMSE | MAPE | Density acc. | Density F1 | Pearson r | Spearman ρ | Exact YOLO echo |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 248.52 | 906.20 | 66.58% | 65.8% | 55.7% | 0.324 | 0.776 | 47.1% |
| LLaVA-Interleave-0.5B | 215.82 | 649.53 | 51.63% | 14.6% | 4.7% | 0.493 | 0.748 | 95.8% |
| Gemma 3 (4B) | 222.54 | 867.36 | 55.78% | 64.6% | 63.2% | 0.228 | 0.833 | 1.3% |
| GPT-6.1 Terra | **134.84** | **494.32** | 45.43% | 76.25% | 72.77% | **0.791** | 0.944 | 16.8% |
| Claude Haiku 5.5 | 220.62 | 1367.09 | 41.26% | 70.31% | 65.97% | 0.555 | 0.900 | 15.1% |
| **Claude Sonnet 5.5** | 198.70 | 1232.68 | **35.97%** | **76.56%** | **77.36%** | 0.753 | **0.946** | 1.3% |

Sonnet has the **best MAPE, density accuracy, density F1 and Spearman correlation** of the six models in this condition, and the second-best MAE and Pearson correlation, behind GPT-6.1 Terra. Its RMSE, however, is worse than that of GPT and of every open model except Haiku's: six predictions above 10,000 remain (Section 6). Caveat: Claude Sonnet 5.5 differs from the open models in scale, architecture and serving, and from GPT in running without visible thinking (Section 7); the experiment cannot attribute differences to any single factor.

---

## 2. Response Reliability: Perfect, With Five Deviations

| Check | Result |
|---|---|
| Responses ending `end_turn` | 1600 / 1600 |
| Truncated / refused / API errors | 0 / 0 / 0 |
| Count and density parsed | 1600 / 1600 each |

1595 responses are exactly `Count: <n>` and `Density: <d>`. **Five responses (0.3%) begin with a visible, one-by-one count of the people in the picture** (up to 972 characters) before ending with the two required lines; all parse correctly. All five are small crowds (true count 7–14, YOLO count 6–23) and the answers are within 0–1 people of the truth on four of them and +7 on the fifth (MAE 1.6). Experiment A produced no such response; as in the 5-shot runs, the YOLO line seems to be what triggers this occasional counting out loud (Section 7).

---

## 3. Where the Predicted Count Actually Comes From

| Source | n | % of 1600 | MAE | Bias |
|---|---|---|---|---|
| Echoes the YOLO count exactly | 21 | 1.3% | 9.0 | −8.9 |
| Within 10% of YOLO, not exact | 282 | 17.6% | 34.3 | — |
| More than 10% **above** YOLO | 1265 | 79.1% | 240.9 | +120.4 |
| More than 10% **below** YOLO | 32 | 2.0% | 102.0 | — |

**Sonnet uses the YOLO count as a floor, not as an answer.** 1499 of 1600 predictions (93.7%) are at or above it, the typical answer is **1.58× the YOLO count** (median ratio; quartiles 1.13× and 3.55×), and only 1.3% are exact echoes — the same as Gemma's 1.3% and far below Haiku (14.1%), GPT (16.8%), Qwen (47.1%) and LLaVA (95.8%). Echoes occur on easy scenes (8.6% of Low-density images, 0.6% of Medium, none of High). B's answer is closer to the YOLO count than A's in 64.6% of images; 1239 of the 1600 count predictions (77%) differ from A's.

**The images the first YOLO run had cut at 300.** For 133 images the count shown to the model rose above 300 once the limit was removed (the highest is now 1,378). Sonnet answers above 300 in 98.5% of these cases and never copies the YOLO count; MAE on them is 414.0 for B, 592.2 for A and 591.6 for YOLO, against 179.2 / 221.7 / 190.5 on the other 1,467 images (where B is slightly better than YOLO). These images carry 17.3% of B's total absolute error.

**Zero YOLO counts.** On the 26 images with a YOLO count of zero the median answer is 46 (maximum 4,200), MAE 426.2.

| Subset | n | Echo rate | MAE — B | MAE — A | MAE — YOLO |
|---|---|---|---|---|---|
| YOLO ≥ 75% of the true count | 438 | 4.6% | 27.7 | 56.6 | 17.5 |
| YOLO < 25% of the true count | 372 | 0.3% | 609.3 | 744.7 | 675.6 |

When YOLO is close, Sonnet moves toward it (MAE 56.6 → 27.7) but stays above YOLO's own 17.5. When YOLO is far too low, MAE falls by 18% (744.7 → 609.3) and ends below YOLO's own level (675.6), but the error stays large.

---

## 4. Density-Stratified Counting Error

| Density | n | MAE | RMSE | Bias |
|---|---|---|---|---|
| Low (0) | 222 | 19.1 | 105.3 | +2.5 |
| Medium (1) | 315 | 50.7 | 220.5 | −16.3 |
| High (2) | 1063 | 280.1 | 1506.8 | +135.8 |

By ground-truth count — MAE / mean bias: 0–10: 1.7 / +1.5; 11–50: 6.8 / +0.4; 51–100: 22.7 / −0.8; 101–500: 91.3 / +5.6; 501–1,000: 404.0 / +128.7; above 1,000: 1,789.8 / +1,072.5. The bias is practically zero up to 500 people. Predictions lean slightly low in count (577 over-counts, 952 under-counts, 71 exact), but the mean signed error is +87.4 because of the large over-counts at the top; the median absolute error is 22.0 and 26.4% of predictions are within ±10% of the truth. Removing the 5 worst predictions lowers MAE from 198.70 to 143.05; the 10 worst account for 36.4% of the total absolute error.

**Density classification**

| Density | Recall |
|---|---|
| Low | 36.5% (81 / 222) |
| Medium | **79.4%** (250 / 315) |
| High | 84.1% (894 / 1063) |

Confusion matrix (rows = truth, columns = prediction): Low [81, 139, 2]; Medium [2, 250, 63]; High [3, 166, 894]. Accuracy of 76.56% (1225 / 1600) is far above the always-"High" baseline of 66.44% (binomial p = 1×10⁻¹⁸). Predicted shares are Low 5.4%, Medium 34.7%, High 59.9% (truth: 13.9% / 19.7% / 66.4%): as in A, the model over-uses Medium (139 of 222 Low images and 166 of 1063 High images are called Medium) instead of defaulting to High as GPT and Haiku do; 204 predictions are denser than the truth and 171 sparser.

---

## 5. Correlation With Ground Truth

- **Pearson r = 0.753**
- **Spearman ρ = 0.946**

Both are above Experiment A's (0.685 / 0.938): with the YOLO count the linear fit improves markedly (the over-counts are smaller), while the ranking of scenes is almost unchanged. Spearman is the highest of the six models in this condition (GPT: 0.944); Pearson is second to GPT's 0.791 and well above every open model (best: LLaVA 0.493) and Haiku (0.555).

---

## 6. Worst-Case Examples

| test_filename | true count | predicted | YOLO count | error |
|---|---|---|---|---|
| 212 | 9,059 | **45,000** | 1 | +35,941 |
| 2203 | 4,622 | 25,000 | 201 | +20,378 |
| 3178 | 7,560 | 20,000 | 9 | +12,440 |
| 2070 | 6,073 | 18,500 | 9 | +12,427 |
| 1343 | 3,428 | 12,000 | 26 | +8,572 |
| 4159 | 6,210 | 12,000 | 55 | +5,790 |

Six predictions exceed 10,000 (as in Experiment A) and together account for **30.1%** of the total absolute error; without them MAE would be 139.51 (descriptive only: the group is defined by the model's own outputs). In four of the six the YOLO count is absurdly low (1–55) and the model, rejecting it, overshoots by a large factor. The maximum prediction is 45,000 (image 212; A: 20,000).

**Same hard images, A vs. B:** the YOLO count removes the worst over-count of A on image 1510 (40,000 → 5,000) and halves it on 2203 (45,000 → 25,000) and 3178 (30,000 → 20,000), but makes 212 worse (20,000 → 45,000, YOLO count 1) and 1343 worse (6,500 → 12,000, YOLO 26); image 814 (true 8,994, YOLO 6) is answered 6,000 in both. **Test image 3411 (true 105; YOLO 110)** — the source of the identical prediction 21,482 in eight Qwen and Gemma conditions — is answered **105**, exactly the true count (A: 85); the anomaly does not reproduce.

**Stock answers.** The most frequent predictions are 85 (68 times), 45 (67), 120 (62), 230 (60), 150 (56), 38 (53), 60 (51) and 420 (46); 56.9% of predictions are multiples of 10 (A: 53.2%; truth 10.4%) and 8.4% multiples of 100 (A: 7.6%; truth 0.9%); of the 128 predictions of 1,000 or more, 91 are multiples of 100.

---

## 7. Reasoning and Cost

| Quantity | Value |
|---|---|
| Requests with more than a bare answer (output > 15 tokens) | **5 of 1600 (0.3%)** (A: 0) |
| Mean / median / max output tokens | 13.8 / 13 / 346 |
| Mean input tokens / request | 464 |
| Total input / output tokens | 741,734 / 22,094 |
| Cost at Batch prices ($1 / $5 per 1M tokens; Anthropic's published rates, to be verified) | ≈ **$0.85** (A: $0.78) |

As in A, Sonnet answers directly on essentially every request. The five exceptions are the small-crowd images described in Section 2: their MAE is 1.6 against 199.3 for the rest, and their density accuracy 60% against 76.6%. Claude Haiku 5.5, by contrast, produced extended output on 95.1% of its zero-shot B requests (mean 243 tokens).

---

## 8. Interpretation

With the YOLO count, Claude Sonnet 5.5 improves on its own zero-shot A on every counting metric (MAE −21.3%, RMSE −24.2%, MAPE −21.0%) and becomes the best model of the study in this condition on MAPE, density accuracy, density F1 and Spearman correlation — while still trailing GPT-6.1 Terra clearly on MAE and RMSE because the model, on a few dense scenes whose YOLO count is implausibly low, rejects the number and overshoots to 12,000–45,000. It hardly ever copies the number (1.3% echoes) and uses it as a floor, which gives a near-zero bias up to 500 people. Density classification is not improved by the count — it is slightly worse than in A — and keeps the same distinctive profile: the best Medium recall of any model (79.4%), modest Low recall (36.5%) and a tendency to over-use the Medium label. The remaining question for this model is whether a written definition of the density classes helps the Low class, which the density-definition experiments will show.

---

## 9. Limitations

- One run, not deterministic; run-to-run variation was not measured, so small differences (e.g. density accuracy against GPT, or A against B) are not meaningful.
- The tail analysis defines groups from the model's own outputs and is descriptive.
- The 133 re-asked answers come from a later batch than the other 1,467. Of 20 unchanged images re-asked as a check, only 7 returned the same count, so a single changed answer cannot be put down to the new YOLO count alone.
- Only effort `medium` was tested; thinking is practically absent at that setting.
- Token prices are Anthropic's published figures and should be re-checked before being quoted.

---

## 10. Status

Zero-shot experiments A and B are complete for Claude Sonnet 5.5 (comparison: `Sonnet_ZeroShot_A_vs_B_Comparison.md`), as are the 5-shot experiments (see `../Five_Shot/`). The density-definition experiments have not yet been run for this model.
