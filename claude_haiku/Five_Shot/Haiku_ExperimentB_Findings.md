# Claude Haiku 5.5 — 5-Shot Experiment B: Findings

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. Claude is not deterministic: of 20 unchanged images re-asked as a check in this condition, 10 returned the same count. GPT-6.1 Terra's changed images were re-asked in the same way, and its B figures quoted here are the new ones.

**Status:** Complete on the full 1600-image JHU-CROWD++ test set. Five labelled support examples + the test image, plus a two-line statement giving the YOLO-predicted count for the test image (identical wording to the other models' 5-shot Experiment B). `claude-haiku-5-5`, Anthropic Messages API, adaptive thinking, effort **medium**, 512 px images, Message Batches API. Sampling parameters cannot be set on this model, so this is a single non-deterministic run. The paired comparison with Experiment A is in `Haiku_A_vs_B_Comparison.md`.

*Data note:* the first version of the Claude notebooks did not write the `yolo_predicted_count` column into the Experiment B CSV, so it was added to the repository copy afterwards. For the 133 re-asked images it now holds the uncapped YOLO count (`scripts/yolo_cap_rerun/`).

---

## 1. Headline Results

**Counting**

| Metric | Value |
|---|---|
| MAE | 210.94 |
| RMSE | 1096.75 |
| MAPE | 42.73% |
| Valid predictions | 1600 / 1600 |

**Density classification**

| Metric | Value |
|---|---|
| Accuracy | 71.38% |
| Precision | 76.35% |
| Recall | 71.38% |
| F1-score | 72.46% |
| Valid predictions | 1600 / 1600 |

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98% on the same images): Experiment B beats it on **MAE and MAPE** but **not on RMSE** (1096.75 vs 710.56) — a few very large errors remain (Section 7). In a paired comparison of absolute error, B is closer to the truth than YOLO on 1087 images versus 288 for YOLO (225 ties; Wilcoxon p ≈ 4×10⁻⁸⁷).

**Against the open-source 5-shot Experiment B runs** (recomputed from the saved `*_experiment_B_evaluated.csv` files):

| Model | MAE | RMSE | MAPE | Density acc. | Density F1 | Pearson r | Spearman ρ | Exact YOLO echo |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 243.58 | 868.52 | 131.96% | 58.1% | 58.9% | 0.147 | 0.646 | 64.1% |
| LLaVA-Interleave-0.5B | 307.23 | 768.82 | 523.31% | 38.9% | 42.6% | 0.120 | 0.405 | 62.9% |
| Gemma 3 (4B) | 228.92 | 868.59 | 88.51% | 66.6% | 62.3% | 0.140 | 0.765 | 1.8% |
| GPT-6.1 Terra | **140.53** | **508.04** | **29.74%** | **77.8%** | **77.5%** | **0.734** | **0.937** | 21.0% |
| **Claude Haiku 5.5** | 210.94 | 1096.75 | 42.73% | 71.4% | 72.5% | 0.521 | 0.879 | 13.0% |

Claude beats every open-source run on MAE, MAPE, density accuracy and both correlations, but its RMSE is the worst of the five models. It is second to GPT-6.1 Terra everywhere except RMSE. Caveat: Claude Haiku 5.5 differs from the open models in scale, architecture and serving, and from GPT in running with little thinking (Section 3).

---

## 2. Response Reliability: Perfect

| Check | Result |
|---|---|
| Responses with stop reason `end_turn` | 1600 / 1600 |
| Truncated / refused responses | 0 |
| API errors | 0 |
| Count and density parsed | 1600 / 1600 each |
| Longest response | 24 characters |

Every response is exactly `Count: <n>` and `Density: <d>` (1308 with a blank line between them, 292 with a single line break). No explanations and no placeholder strings. Cost at Batch prices ($0.05 / $0.25 per million input / output tokens, Anthropic's published rates for Claude Haiku 5.5; verify): ≈ **$0.17** (3,034,558 input and 66,566 output tokens).

---

## 3. Thinking: Still Rare, but Twice as Common as Without the YOLO Line

Output length shows when the model thought (a bare answer is about 13 tokens): **1433 of 1600 requests (89.6%) were answered directly**, 167 (10.4%) produced longer output (166 of them more than 100 tokens; maximum 716). In Experiment A the figure was 91 (5.7%). The requests with longer output have a similar MAE (209.3 against 211.1) but a lower density accuracy (59.9% against 72.7%); they are somewhat more likely on Low-density images (14.4% of Low, 10.8% of Medium, 9.5% of High). Thinking text is not returned by default, so its content is unknown, and the API does not report thinking tokens separately.

---

## 4. Where the Predicted Count Comes From

| Source | n | % of 1600 | MAE | Bias |
|---|---|---|---|---|
| Exact echo of the YOLO count | 208 | 13.0% | 203.2 | −202.6 |
| Within 10% of YOLO, not exact | 434 | 27.1% | 129.3 | — |
| More than 10% **above** YOLO | 942 | 58.9% | 251.4 | −29.6 |
| More than 10% **below** YOLO | 16 | 1.0% | 144.4 | — |

**The answer is usually at or above the YOLO count:** 1454 of 1600 (90.9%), with a typical answer of **1.20×** the YOLO count (median ratio; quartiles 1.02× and 2.37×) — a milder "floor and revise upward" than GPT's (99.7%, 1.65×). **Exact echoes are 13.0%**, between Gemma (1.8%) and GPT (21.0%) and far below Qwen (64.1%) and LLaVA (62.9%); the echo rate is 23.4% on Low-density images, 10.5% on Medium and 11.6% on High. Echoes are costly: they have an MAE of 203.2 and a mean bias of −202.6, because the echoed count is often far below the truth. Only 17 predictions (1.1%) equal a support count (16 of them not also a YOLO echo), so the support examples are not being copied. B's answer is closer to the YOLO count than its own Experiment A answer in 93.4% of images, and 96.4% of count predictions differ from A's.

**How the model treats a plausible versus an implausible YOLO count** (groups defined with the ground truth, which the model does not see — this describes behaviour, not a rule the model is known to follow):

| Subset | n | Exact echo of YOLO | MAE: B | MAE: A | MAE: YOLO itself |
|---|---|---|---|---|---|
| YOLO is at least 75% of the true count | 438 | **25.6%** | 22.9 | 102.4 | 17.5 |
| YOLO is below 25% of the true count | 372 | **5.4%** | 628.1 | 837.9 | 675.6 |

When YOLO is credible the model adopts it in about a quarter of cases and its error falls to less than a quarter of what it had without it; when YOLO is wildly low it mostly does not copy it, and its error still falls (838 → 628, below YOLO's own 676).

**The images the first YOLO run had cut at 300.** For 133 images the count shown to the model rose above 300 once the limit was removed (the highest YOLO count in the test set is now 1,378). On those images Claude answers above 300 in 97.7% of cases and copies the YOLO count in 24.8%; its MAE is 559.0 (Experiment A: 1135.3; YOLO: 591.6), and they carry 22.0% of B's total absolute error. On the other 1,467 images the MAE is 179.4 for B, 269.8 for A and 190.5 for YOLO. **Zero YOLO counts:** 26 images; the median answer is 24 (maximum 4,500), MAE 405.2.

---

## 5. Density Classification

Always predicting "High" scores 66.44%; Claude's 71.38% (1142 / 1600) is above it (binomial p ≈ 2×10⁻⁵) but by a smaller margin than Experiment A's.

| Density | n | Recall |
|---|---|---|
| Low | 222 | 39.6% (88 / 222) |
| Medium | 315 | 60.0% (189 / 315) |
| High | 1063 | 81.4% (865 / 1063) |

Confusion matrix (rows = ground truth, columns = predicted):

| | Pred Low | Pred Medium | Pred High |
|---|---|---|---|
| **True Low** | 88 | 120 | 14 |
| **True Medium** | 17 | 189 | 109 |
| **True High** | 9 | 189 | 865 |

Predicted shares are Low 7.1% / Medium 31.1% / High 61.8% (truth: 13.9% / 19.7% / 66.4%): the model now over-predicts *Medium* and under-predicts High (189 High images are called Medium), the reverse of its Experiment A bias. Errors are balanced in direction (215 predictions sparser than the truth, 243 denser). Per-class recall (Low / Medium / High) of the 5-shot B runs: Qwen 26.6 / 32.4 / 72.3, LLaVA 21.6 / 35.9 / 43.5, Gemma 1.8 / 41.6 / 87.5, GPT 59.9 / 47.9 / 90.4, **Claude 39.6 / 60.0 / 81.4** — the best Medium recall of the five.

---

## 6. Density-Stratified Counting Error

| Density | n | MAE | RMSE | Bias |
|---|---|---|---|---|
| Low (0) | 222 | 17.8 | 61.1 | −10.3 |
| Medium (1) | 315 | 60.3 | 183.4 | −56.2 |
| High (2) | 1063 | 295.9 | 1341.6 | −101.5 |

*(bias = mean signed error, predicted − ground truth; negative = under-counts.)*

| True count | n | MAE | Mean bias |
|---|---|---|---|
| 0–10 | 58 | 3.8 | +3.1 |
| 11–50 | 378 | 8.3 | −1.9 |
| 51–100 | 301 | 26.8 | −6.4 |
| 101–500 | 625 | 101.4 | −40.6 |
| 501–1,000 | 126 | 455.7 | −141.3 |
| 1,001+ | 112 | 1,833.1 | −734.7 |

Counting is excellent on sparse scenes (MAE 3.8 for 0–10 people, 8.3 for 11–50) and degrades with crowd size, now with an **under-count** above 100 people (the direction of YOLO's own bias). Overall: 358 over-counts, 1174 under-counts, 68 exact; mean signed error −80.0; median absolute error 28.0; 19.6% of predictions within ±10% of the truth. Removing the 5 worst predictions lowers MAE from 210.94 to 170.12; the 10 worst account for 25% of the total absolute error.

---

## 7. Worst Cases and Stock Numbers

| test_filename | true count | predicted | YOLO count | abs. error |
|---|---|---|---|---|
| 212 | 9,059 | **45,000** | 1 | 35,941 |
| 3015 | 895 | 11,000 | 11 | 10,105 |
| 814 | 8,994 | **38** | 6 | 8,956 |
| 3539 | 6,757 | 812 | 831 | 5,945 |
| 3178 | 7,560 | 2,350 | 9 | 5,210 |
| 1795 | 5,681 | 1,420 | 950 | 4,261 |

The two largest errors are over-counts on images where YOLO is almost zero (counts of 1 and 11): the model rejects the implausible number and overshoots wildly (45,000 for a crowd of 9,059 — the largest prediction in the run). Large predictions are much rarer than in Experiment A: 2 exceed 10,000 (A: 5) and 5 reach 5,000 or more (A: 26). Image 814 shows the opposite failure, adopting a tiny YOLO count (6) as 38. **Test image 3411** (true count 105; the identical value 21,482 in eight Qwen and Gemma conditions) is answered **110**, exactly the YOLO count. **Image 1510**, which Experiment A answered 60,000, is answered 41 (the YOLO count). **Image 3178** (YOLO count 9) is answered 2,350 rather than copying the 9.

**Stock numbers fade, but do not vanish:** the most frequent answers are 412 (66 times), 58 (58), 27 (44), 52 (42) and 41 (39) — 412 persists, but the Experiment A default of 1200 (70 times) is gone. Multiples of 100 are 3.3% of predictions (A: 15.9%; truth 0.9%), and 42 of the 60 predictions of 1,000 or more are multiples of 100.

---

## 8. Correlation With Ground Truth

- **Pearson r = 0.521**
- **Spearman ρ = 0.879**

Both are far above the open-source 5-shot B runs (best: Pearson 0.147 for Qwen, Spearman 0.765 for Gemma) and below GPT's (0.734 / 0.937). Compared with Experiment A (0.520 / 0.871), Pearson is unchanged and Spearman slightly higher.

---

## 9. Interpretation

With five labelled examples and a YOLO count, Claude Haiku 5.5 is ahead of every open-source run on this condition: MAE 210.94 and MAPE 42.73% (both also better than the YOLO baseline), the best Medium-density recall of any model, perfect reliability, and a cost of 17 cents for the whole run. It uses the YOLO number as a lower bound to revise upward (91% of answers at or above it, median 1.20×) rather than as an answer to copy (13.0% exact echoes), which turns the systematic over-count of Experiment A into a mild under-count. Two limitations stand out: the **heavy tail** remains (RMSE 1096.75, worse than YOLO's 710.56, driven by outliers such as 45,000 and 11,000 on images with YOLO counts of 1 and 11), and **density accuracy is lower than without the YOLO count** (71.4% against 74.7%), with a swing from over-predicting High to over-predicting Medium (see the comparison document).

---

## 10. Limitations

- Single non-deterministic run; variance between runs was not measured.
- Only effort `medium` was tested, and the model answered directly on 89% of images.
- The subset analysis in Section 4 uses the ground truth to define groups; it describes behaviour and does not show an explicit plausibility rule.
- The 133 re-asked answers come from a later batch than the other 1,467. Claude is not deterministic: of 20 unchanged images re-asked as a check, only 10 returned the same count, so a single changed answer cannot be put down to the new YOLO count alone.
- The YOLO column in the repository copy of the CSV was added after the run (see the data note above).
- Prices are Anthropic's published figures and should be re-checked before being quoted.

---

## 11. Status

5-shot Experiment B is complete for Claude Haiku 5.5 (see also `Haiku_ExperimentA_Findings.md` and `Haiku_A_vs_B_Comparison.md`). The zero-shot and density-definition experiments have not yet been run for this model.
