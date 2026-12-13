# Claude Haiku 5.5 — Zero-Shot Experiment B: Findings

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. Claude is not deterministic: of 20 unchanged images re-asked as a check in this condition, 4 returned the same count. GPT-6.1 Terra's changed images were re-asked in the same way, and its B figures quoted here are the new ones.

**Status:** Complete on the full 1600-image JHU-CROWD++ test set. No support examples. Same zero-shot prompt as Experiment A, with one addition: a two-line statement giving the YOLO-predicted count for the test image (identical wording to the other models' zero-shot Experiment B). `claude-haiku-5-5`, Anthropic Messages API (Message Batches), adaptive thinking, effort **medium**, 512 px images. Sampling parameters cannot be set on this model, so this is a single non-deterministic run.

---

## 1. Headline Results

**Counting**

| Metric | Value |
|---|---|
| MAE | 220.62 |
| RMSE | 1367.09 |
| MAPE | 41.26% |
| Valid predictions | 1600 / 1600 |

**Density classification**

| Metric | Value |
|---|---|
| Accuracy | 70.31% |
| Precision | 70.04% |
| Recall | 70.31% |
| F1-score | 65.97% |
| Valid predictions | 1600 / 1600 |

**Correlation:** Pearson r = 0.555, Spearman ρ = 0.900.

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98%): Experiment B beats it on MAPE (41.26% vs 48.98%) and narrowly on MAE (220.62 vs 223.84) but **not on RMSE** (1367 vs 711). In a paired comparison of absolute error B is closer to the truth on **1074 images**, YOLO on 273 (253 ties; Wilcoxon p = 1×10⁻⁸⁸). Against Experiment A (MAE 482.64) counting error is 54.3% lower; the full paired comparison is in `Haiku_ZeroShot_A_vs_B_Comparison.md`.

**Against the other zero-shot Experiment B runs:**

| Model | MAE | RMSE | MAPE | Density acc. | Density F1 | Pearson r | Spearman ρ | Exact YOLO echo |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5-VL-3B | 248.52 | 906.20 | 66.58% | 65.8% | 55.7% | 0.324 | 0.776 | 47.1% |
| LLaVA-Interleave-0.5B | 215.82 | 649.53 | 51.63% | 14.6% | 4.7% | 0.493 | 0.748 | 95.8% |
| Gemma 3 (4B) | 222.54 | 867.36 | 55.78% | 64.6% | 63.2% | 0.228 | 0.833 | 1.3% |
| GPT-6.1 Terra | **134.84** | **494.32** | 45.43% | **76.25%** | **72.77%** | **0.791** | **0.944** | 16.8% |
| **Claude Haiku 5.5** | 220.62 | 1367.09 | **41.26%** | 70.31% | 65.97% | 0.555 | 0.900 | 15.1% |

Claude has the **lowest MAPE of all five models** (41.26%, GPT 45.43%) — most of its answers are proportionally close — but its MAE is only about the same as LLaVA's or Gemma's (which largely copy or ignore the YOLO count) and its RMSE is the worst of the five, because five predictions above 10,000 remain (Section 6). Density accuracy and both correlations are second to GPT and far above the open models. As always, Claude differs from the open models in scale, architecture, serving and adaptive thinking, so the gaps cannot be attributed to one cause.

---

## 2. Response Reliability: Perfect

| Check | Result |
|---|---|
| Responses ending `end_turn` | 1600 / 1600 |
| Truncated / refused / API errors | 0 / 0 / 0 |
| Count and density parsed | 1600 / 1600 each |
| Longest response | 24 characters |

Every response is exactly `Count: <n>` and `Density: <d>` (922 with a single line break, 678 with a blank line between them; both parse). No explanations and no degenerate strings. Cost at Batch prices ($0.05 / $0.25 per 1M tokens; Anthropic's published rates, to be verified): **≈ $0.13**, mean 243 output tokens per request (median 184; thinking is included in this figure).

---

## 3. Where the Predicted Count Actually Comes From

| Source | n | % of 1600 | MAE | Bias |
|---|---|---|---|---|
| Echoes the YOLO count exactly | 241 | 15.1% | 109.6 | −109.1 |
| Within 10% of YOLO, not exact | 355 | 22.2% | 91.3 | — |
| More than 10% **above** YOLO | 986 | 61.6% | 297.1 | +44.3 |
| More than 10% **below** YOLO | 18 | 1.1% | 67.0 | — |

**The answer is rarely below the YOLO count.** 1489 of 1600 predictions (93.1%) are equal to or above it. The typical answer is **1.28× the YOLO count** (median ratio; quartiles 1.02× and 2.8×): the model uses the number as a floor and revises upward, less aggressively than GPT (1.76×). 1477 count predictions (92%) differ from Experiment A's, and B's answer is closer to the YOLO count than A's in 86.1% of images.

**Exact echoes are the minority (15.1%)** — between Gemma (1.3%) and Qwen (47.1%) and close to GPT (16.8%). They concentrate on easy scenes: echo rate 23.9% on Low, 20.3% on Medium, 11.7% on High images; there is little difference between requests with and without extended thinking (15.0% and 16.5%).

**The images the first YOLO run had cut at 300.** For 133 images the count shown to the model rose above 300 once the limit was removed. On those images it answers above 300 in **99.2%** of cases and copies the YOLO count in 13.5%; MAE is 424.2 for B, 1205.9 for A and 591.6 for YOLO itself. On the other 1,467 images the figures are 202.2 / 417.1 / 190.5 (YOLO is then slightly better than B). The 133 images contribute 16.0% of B's total absolute error.

**Zero YOLO counts.** On the 26 images with a YOLO count of 0, the median answer is 20 (maximum 5,200) and MAE is 483.0 — the model rejects the zero but its replacement is unreliable.

**When YOLO is nearly right vs. very wrong:**

| Subset | n | Echo rate | MAE — B | MAE — A | MAE — YOLO |
|---|---|---|---|---|---|
| YOLO ≥ 75% of the true count | 438 | 31.3% | 26.9 | 69.4 | 17.5 |
| YOLO < 25% of the true count | 372 | 4.8% | 691.4 | 1466.5 | 675.6 |

When YOLO is close, Claude moves toward it (MAE 69.4 → 26.9) but is still a little worse than copying it. When YOLO is far too low, Claude recovers more than half of the A error (1467 → 691), ending at about YOLO's own level.

---

## 4. Density-Stratified Counting Error

| Density | n | MAE | RMSE | Bias |
|---|---|---|---|---|
| Low (0) | 222 | 21.7 | 117.6 | −20.5 |
| Medium (1) | 315 | 101.9 | 887.7 | +2.9 |
| High (2) | 1063 | 297.4 | 1605.2 | −11.2 |

*(bias = mean signed error, predicted − ground truth; positive = over-counts.)* By true count — MAE / mean bias: 0–10: 1.4 / +0.9; 11–50: 8.3 / −3.9; 51–100: 28.5 / −1.7; 101–500: 99.4 / −16.5; 501–1,000: 484.2 / −17.8; above 1,000: 1,946.9 / −9.7. Predictions are now strongly sign-skewed *downward* (389 over-counts, 1145 under-counts, 66 exact; mean signed error −9.7, with a few giant over-counts offsetting the many small under-counts), the median absolute error is 28.0 and 20.0% of predictions are within ±10% of the truth. Removing the 5 worst predictions lowers MAE from 220.62 to 155.97; the 10 worst account for 37.4% of the total absolute error.

**Density classification**

| Density | Recall |
|---|---|
| Low | 15.8% (35 / 222) |
| Medium | 23.8% (75 / 315) |
| High | 95.5% (1015 / 1063) |

Confusion matrix (rows = truth, columns = prediction): Low [35, 142, 45]; Medium [3, 75, 237]; High [1, 47, 1015]. 70.31% accuracy (1125 / 1600) is above the always-"High" baseline of 66.44% (one-sided binomial p = 5×10⁻⁴), but it is carried by High recall. The model predicts "High" for 81.1% of images (truth: 66.4%), "Medium" for 16.5% and "Low" for 2.4%; 424 images are called denser than the truth and only 51 sparser.

---

## 5. Correlation With Ground Truth

- **Pearson r = 0.555**
- **Spearman ρ = 0.900**

Both are little changed from Experiment A (0.580 / 0.899): the YOLO count corrects the scale of the answers without changing how the model *ranks* scenes. Spearman is above Gemma's 0.833 (the best open-source zero-shot B value) and below GPT's 0.944; Pearson (0.555) is above every open model (best: LLaVA 0.493) and well below GPT (0.791).

---

## 6. Worst-Case Examples

| test_filename | true count | predicted | YOLO count | error |
|---|---|---|---|---|
| 4056 | 6,660 | **45,000** | 10 | +38,340 |
| 212 | 9,059 | 30,000 | 1 | +20,941 |
| 3281 | 2,397 | 18,000 | 5 | +15,603 |
| 4159 | 6,210 | 21,456 | 55 | +15,246 |
| 3015 | 895 | 15,000 | 11 | +14,105 |
| 814 | 8,994 | **16** | 6 | −8,978 |

Five predictions exceed 10,000 (A: 15; maximum 45,000, down from 87,412) and together they account for **29.5%** of the total absolute error. In every one of them the YOLO count is absurdly low (1–55): the model recognises that the number cannot be right and overshoots by a large factor. Image 814 is the opposite case — YOLO says 6, the truth is 8,994, and the model answers 16, adopting the bad number. Without the five large predictions MAE would be 155.97 (descriptive only; the group is defined by the model's own outputs).

**Test image 3411 (true count 105; YOLO 110)** — the source of the identical prediction 21,482 in eight Qwen and Gemma conditions — is answered **118** (A: 175); the anomaly does not reproduce.

**Same hard images, A vs. B:**

| Image | True | YOLO | A | B |
|---|---|---|---|---|
| 2203 | 4,622 | 201 | 87,412 | 2,500 |
| 1510 | 3,641 | 41 | 50,000 | 2,500 |
| 2542 | 4,113 | 853 | 20,000 | 3,200 |
| 1343 | 3,428 | 26 | 15,420 | 4,200 |
| 3178 | 7,560 | 9 | 7,500 | 2,000 |
| 4056 | 6,660 | 10 | 45,000 | 45,000 |
| 212 | 9,059 | 1 | 45,000 | 30,000 |

The YOLO count fixes several of the placeholder-style over-counts of Experiment A (2203, 1510, 2542, 1343) but not the cases where YOLO is itself near zero (4056, 212); and on 3178 it turns a near-perfect A answer (7,500) into a poor one (2,000).

**Stock answers.** Rounding is less pronounced than in A: multiples of 10 are 29.0% of predictions (A: 46.4%; truth: 10.4%), multiples of 100 are 4.4% (A: 9.4%; truth 0.9%); of 80 predictions of 1,000 or more, 49 are multiples of 100. Most frequent answers: 12 (30 times), 350 (25), 20 and 24 (24 each), 180 (23). The A default of 180 (74 times) loses most of its weight.

---

## 7. Reasoning and Cost

| Quantity | Value |
|---|---|
| Requests with more than a bare answer (output > 15 tokens) | 1521 of 1600 (95.1%) |
| Mean / median / max output tokens | 243 / 184 / 932 |
| Mean input tokens / request | 464 |
| Total input / output tokens | 741,734 / 389,115 |
| Cost at Batch prices (Anthropic's published rates, to be verified) | ≈ **$0.13** |

As in A, the model thinks on nearly every request; the YOLO line adds about 22% to output length (199 → 243 tokens). Thinking is not reported separately, so output length is a proxy. It correlates negatively with true count (Spearman ρ = −0.49) and with absolute error (ρ = −0.33):

| Output-length quartile | n | MAE | Density accuracy | Median true count | Echo rate |
|---|---|---|---|---|---|
| ≤ 141 tokens | 395 | 129.0 | 89.1% | 180 | 12.4% |
| 142–183 | 403 | 421.7 | 84.1% | 212 | 9.2% |
| 184–322 | 403 | 183.0 | 68.0% | 93 | 13.2% |
| > 322 | 399 | 146.2 | 40.1% | 37 | 25.6% |

(Associations, not causal claims.) The longest answers are small crowds, where the model deliberates, echoes YOLO most often (25.6%) and gets the counts right but the density label wrong (40% accuracy).

---

## 8. Interpretation

With the YOLO count, Claude Haiku 5.5 improves every counting metric over zero-shot A (MAE −54%, RMSE −60%, MAPE 69.8% → 41.3%) and reaches the best MAPE of any model in this condition. It is now level with the YOLO baseline on MAE (221 against 224) but still far behind on RMSE. The reason is the same as in A: a handful of dense scenes whose YOLO count is implausibly low (1–55) are answered with 15,000–45,000. The model treats the YOLO number as a floor and, when it distrusts it, overshoots. Density is unaffected or slightly worse (70.31% vs 71.62%): the count says nothing about where the dataset draws class boundaries, and the model's "High" bias (81%) is unchanged. In relation to GPT, which also uses the number as a floor but overshoots far less, the two models differ mainly in how well-calibrated the revision is.

---

## 9. Limitations

- One run, not deterministic; run-to-run variation was not measured, so small differences (e.g. in density accuracy) should be read with sampling noise in mind.
- The 133 re-asked answers come from a later batch than the other 1,467. Of 20 unchanged images re-asked as a check, only 4 returned the same count, so a single changed answer cannot be put down to the new YOLO count alone.
- The tail analysis defines groups from the model's own outputs and is descriptive.
- The downloaded B CSV did not contain `yolo_predicted_count`; it was added to the repository copy afterwards and holds the uncapped count for the 133 re-asked images.
- Token prices are Anthropic's published figures and should be re-checked before being quoted.

---

## 10. Status

Zero-shot Experiments A and B are complete for Claude Haiku 5.5 (comparison: `Haiku_ZeroShot_A_vs_B_Comparison.md`), as are the 5-shot experiments (see `../Five_Shot/`). The density-definition experiments have not yet been run for this model.
