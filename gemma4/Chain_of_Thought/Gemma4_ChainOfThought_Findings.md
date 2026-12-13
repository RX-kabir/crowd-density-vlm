# Gemma 4 12B — Chain of Thought (reasoning mode), all six conditions, 400-image subset

**Status:** Complete: six runs (5-shot, zero-shot, zero-shot + density definition; each Experiment A and B) on the same fixed random subset of **400 of the 1,600 test images** (stratified by density class: Low 55 / Medium 79 / High 266, seed 42; identical images in every run). Reasoning is switched on in the chat template (`THINKING = True`); the reasoning text is stored in the `thinking` column of the CSVs (`gemma4_experiment_*_cot[_evaluated].csv` in the three condition folders). Direct-answer results on all 1,600 images are in the condition folders' findings files.

**Differences from the direct runs (read before comparing):**
- **Sampled decoding** (temperature 1.0, top-p 0.95, top-k 64, fixed seed, Google's recommended setting), not greedy: greedy decoding looped in a 64-image pilot (5 of 64 reasoning traces finished by themselves against 22 of 64 with sampling).
- **Reasoning budget of 2,048 tokens.** If the model has not finished reasoning by then, the text "I have to stop here and give my final answer now, based on what I have seen so far." is appended and the model answers (column `reasoning_forced`).
- Only 400 images, so 95% intervals on an accuracy are about ±4 points. Each condition is a single run.

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones. In the chain-of-thought runs 32 of the 400 subset images changed; because decoding is sampled and only 0 to 2 of the 20 unchanged check images gave the same answer again, part of any change in a B chain-of-thought number is chance.

All direct-vs-CoT comparisons below use the **same 400 images** (the direct run restricted to the subset). Figures: `gemma4CoT_fig1..5_*.png` (summaries) and `gemma4CoT_<condition>_fig1..4_*.png` (scatter, MAE by class, confusion, bias for each CoT condition). Full table: [`../../Final_Comparison/gemma4_direct_vs_cot_summary.md`](../../Final_Comparison/gemma4_direct_vs_cot_summary.md).

---

## 1. Headline Results

| Condition | Exp. | Mode | Density acc. % | F1 % | Recall L / M / H % | MAE | Median AE | MAPE % |
|---|---|---|---|---|---|---|---|---|
| 5-shot | A | direct | 77.50 | 78.35 | 78 / 54 / 84 | 226.55 | 40.0 | 53.57 |
| | | **CoT** | **81.00** | 80.67 | 75 / 49 / 92 | 324.03 | 69.5 | 106.00 |
| 5-shot | B | direct | 71.25 | 72.85 | 67 / 52 / 78 | 312.86 | 34.5 | 45.26 |
| | | **CoT** | **80.75** | 80.37 | 71 / 48 / 92 | 203.07 | 42.5 | 68.22 |
| Zero-shot | A | direct | 74.25 | 70.45 | 33 / 23 / 98 | 163.22 | 35.0 | 34.79 |
| | | **CoT** | **76.75** | 72.42 | 53 / 18 / 99 | 286.54 | 44.0 | 53.56 |
| Zero-shot | B | direct | 74.00 | 69.88 | 29 / 23 / 98 | 210.74 | 27.0 | 35.78 |
| | | **CoT** | **76.75** | 74.02 | 47 / 27 / 98 | 417.84 | 35.5 | 63.20 |
| ZS + density def. | A | direct | 81.50 | 80.34 | 51 / 49 / 97 | 159.64 | 32.0 | 33.56 |
| | | **CoT** | **78.75** | 77.05 | 44 / 42 / 97 | 414.38 | 40.0 | 78.19 |
| ZS + density def. | B | direct | 80.25 | 78.78 | 49 / 44 / 97 | 199.40 | 30.5 | 34.44 |
| | | **CoT** | **80.00** | 79.17 | 51 / 49 / 95 | 417.47 | 36.0 | 72.02 |

The always-"High" baseline on this subset is 66.5% (266 of 400); all twelve rows are far above it.

## 2. Does Reasoning Help? Paired Tests on the Same 400 Images

| Condition | Exp. | Accuracy change | Images fixed / broken by CoT | McNemar p | Counting (Wilcoxon on abs. error) |
|---|---|---|---|---|---|
| 5-shot | A | +3.50 | 33 / 19 | 0.070 | CoT worse, p < 1e-4 |
| 5-shot | B | **+9.50** | **57 / 19** | **< 1e-4** | no difference (p = 0.56) |
| Zero-shot | A | +2.50 | 19 / 9 | 0.087 | CoT worse, p < 1e-4 |
| Zero-shot | B | +2.75 | 20 / 9 | 0.061 | CoT worse, p = 1e-4 |
| ZS + density def. | A | −2.75 | 9 / 20 | 0.061 | CoT worse, p = 0.008 |
| ZS + density def. | B | −0.25 | 16 / 17 | 1.0 | CoT worse, p = 0.025 |

**Density classification.** Reasoning gives a gain wherever the model lacks a definition of the classes: +2.5 to +3.5 points in three conditions, none individually significant at 5% with 400 images, and **+9.5 points (p < 1e-4) in 5-shot with the YOLO count**. Where the density definition is already in the prompt, reasoning adds nothing (−2.75 and −0.25 points). **A written definition is worth more than reasoning and costs nothing:** on these 400 images, zero-shot with the definition and no reasoning reaches 81.5% / 80.25%, above every zero-shot CoT run (76.75%); only 5-shot with reasoning (81.0% / 80.75%) matches it.

**Where the gain comes from.** Reasoning raises Low recall in zero-shot (33 → 53% in A, 29 → 47% in B; it behaves a little like a definition) and raises High recall in 5-shot (84 → 92%, 78 → 92%), but **Medium recall does not improve** (54 → 49, 52 → 48, 23 → 18, 23 → 27, 49 → 42, 44 → 49) and stays the weakest class, with Medium crowds mostly called High (e.g. zero-shot A, CoT: 62 of 79).

**Counting.** Reasoning is worse in five of six conditions on the mean (MAE 324 vs 227, 287 vs 163, 418 vs 211, 414 vs 160, 417 vs 199) and the median error is higher in all six (e.g. 69.5 vs 40). The only exception, 5-shot B (MAE 203 vs 313), is not significant: its direct mean is inflated by a few large errors, and the median is worse with reasoning (42.5 vs 34.5). Section 4 explains why.

## 3. How Reasoning Ended: Mostly Cut by the Budget

| Condition | Exp. | Finished by itself | Cut by the 2,048-token budget | Mean reasoning tokens |
|---|---|---|---|---|
| 5-shot | A | 75 (19%) | 325 (81%) | 1,955 |
| 5-shot | B | 134 (34%) | 266 (66%) | 1,849 |
| Zero-shot | A | 132 (33%) | 268 (67%) | 1,782 |
| Zero-shot | B | 198 (50%) | 202 (50%) | 1,668 |
| ZS + density def. | A | 91 (23%) | 309 (77%) | 1,886 |
| ZS + density def. | B | 184 (46%) | 216 (54%) | 1,686 |

(Reasoning tokens include the forced stop; the direct runs use a mean of 11.5 output tokens, so a reasoning run generates about 150 times more text.)

**What the model does.** It counts by enumeration: "Person in a dark jacket: 118 ... 119 ...". In 24–49% of the traces (by condition) there is a run of at least 30 consecutive numbers. When the budget cuts the enumeration, the number in the final answer is wherever the enumeration had got to, which has no relation to the crowd size. Medium crowds, the crowd size at which this person-by-person counting is most tempting, are the ones most often cut (75–95% across conditions) and have the worst recall.

**Finished vs cut, same images.**

| Condition | Exp. | Accuracy when finished (direct on the same rows) | Accuracy when cut (direct on the same rows) | Mean true count: finished / cut |
|---|---|---|---|---|
| 5-shot | A | 92.0 (93.3) | 78.5 (73.8) | 715 / 278 |
| 5-shot | B | 88.8 (82.1) | 76.7 (65.8) | 605 / 236 |
| Zero-shot | A | 81.8 (75.0) | 74.3 (73.9) | 451 / 315 |
| Zero-shot | B | 87.4 (82.3) | 66.3 (65.8) | 491 / 232 |
| ZS + density def. | A | 91.2 (95.6) | 75.1 (77.3) | 766 / 240 |
| ZS + density def. | B | 90.2 (90.2) | 71.3 (71.8) | 476 / 261 |

Rows where the model finished reasoning on its own look much more accurate (82–92%), but **this is a selection effect, not an effect of reasoning**: they are the large crowds, which are easy to classify as High, and the direct answer on the very same rows is about as accurate (within 0–7 points, and higher in two conditions). The paired gain of reasoning is concentrated in 5-shot B (+6.7 points on finished rows, +10.9 on cut rows). Reasoning length hardly tracks crowd size (Spearman ρ between reasoning tokens and true count: −0.28 to +0.18).

## 4. Why the Count Metrics Are Worse (and How Far to Trust Them)

The mean absolute error and RMSE of the reasoning runs are dominated by a few runaway numbers: **the four largest errors alone make up 20–61% of the total absolute error** in a run, with predicted counts as large as 18,500 (5-shot A), 28,432 (zero-shot A), 50,000 (zero-shot B), 48,231 and 85,432 (density definition A and B) for images whose true count is below 10,000. The RMSE of the reasoning runs (574 to 4,263) is therefore uninformative; the median is the honest number. Dropping the largest 1% of errors in each run (`Final_Comparison/gemma4_direct_vs_cot_summary.md`) still leaves reasoning worse in five of six conditions (e.g. 208 vs 147, 189 vs 126, 178 vs 125) and better only in 5-shot B (164 vs 168).

For the 50–81% of images where reasoning was cut by the budget, the count in the answer is an artifact of where the cut fell, so **count metrics of the cut rows should not be read as a counting ability of the model**. The density label is more robust: the model often has its classification clear before the enumeration is finished.

**With vs without the YOLO count under reasoning:** see [`Gemma4_CoT_YOLO_Count_Effect.md`](Gemma4_CoT_YOLO_Count_Effect.md): no change in density accuracy (while it hurt direct 5-shot answers), a better typical counting error, answers that revise the YOLO number instead of copying it, shorter reasoning.

**Patterns in the reasoning text** (the supervisor's question): see [`Gemma4_ReasoningPatterns.md`](Gemma4_ReasoningPatterns.md): a fixed template that changes with the prompt, three counting strategies chosen by crowd size, guessing numbers for crowds that cannot be counted, invented consecutive numbers, restarting recounts, and copying the density definition into the reasoning.

## 5. Conclusions for the Write-Up

1. **Chain of thought is not an accuracy upgrade for this task.** It helps density classification when the prompt lacks a class definition (+2.5 to +9.5 points; only the 5-shot B gain is significant) and does nothing when the definition is in the prompt; it does not help Medium crowds; it makes counts worse, at about 150 times the generated tokens.
2. **The cheapest fix is the best:** a written density definition beats reasoning (Section 2) and keeps answers at about 11 tokens.
3. **Counting by enumeration is the failure mode:** the model tries to list every person, runs out of budget in 50–81% of cases and then guesses. This is a property of the setup used (2,048-token budget, sampled decoding); a larger budget was not tested, and a 400-image subset leaves a ±4-point uncertainty on each accuracy.

## 6. Caveats

Sampling vs greedy differ between the two modes; a single run per condition; 400 images per condition; reasoning budget 2,048 tokens (chosen for cost; an unlimited budget might change the finished-by-itself shares and the conclusions about counts); the reasoning text is analysed in [`Gemma4_ReasoningPatterns.md`](Gemma4_ReasoningPatterns.md) (keyword counts on all 2,400 traces, no systematic manual reading).
