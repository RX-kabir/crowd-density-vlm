# Gemma 4 12B — Chain of Thought With and Without the YOLO Count (Experiment A vs B)

**Question:** what changes when the prompt includes the YOLO detector's count (Experiment B) compared with the image alone (Experiment A), when the model **reasons first** — and is that the same as what happens with direct answers?

**Data:** the six chain-of-thought runs on the fixed 400-image subset (5-shot, zero-shot, zero-shot + density definition; each A and B), compared **image by image** with each other, and with the direct-answer runs restricted to the same 400 images. Same decoding as in [`Gemma4_ChainOfThought_Findings.md`](Gemma4_ChainOfThought_Findings.md) (sampled, 2,048-token reasoning budget). Because the decoding is sampled, an A-vs-B difference of about one accuracy point is within noise. Figures: `gemma4CoTyolo_fig1..8_*.png`; tables as CSV: `gemma4CoTyolo_*.csv` (same folder).

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones. Only 32 of the 400 images changed, and the reasoning is sampled (0 to 2 of 20 unchanged check images gave the same answer again), so small changes against the earlier version of this note are chance.

**What the YOLO count is worth on these 400 images:** YOLO alone has MAE 256.3 and median error 48. It is within 20% of the truth for only **19%** of the images and below 60% of the truth for **249 of 400 (62%)**; 103 images have more than 300 people, and the first YOLO run had cut 32 of those at 300. So the count is a useful hint for roughly a third of the images and a misleading one for the rest.

---

## 1. Summary

1. **Density accuracy: the YOLO count changes nothing with reasoning** (±1.25 points, McNemar p of about 0.5 or higher in all three conditions, as many images won as lost). **With direct answers it hurt** in 5-shot (77.5% → 71.25%, p = 0.0019). Reasoning removes that penalty.
2. **Typical counting error: the sign flips.** With reasoning, the YOLO count lowers the median error (70 → 43, 44 → 36, 40 → 36 people) and the mean error without the largest 1% of errors (−21%, −2%, −8%). With direct answers that mean error goes the other way (+14%, +4%, +9%), although the median is a little better (40 → 35, 35 → 27, 32 → 31).
3. **Mean error and RMSE do not show it** because a few runaway counts dominate them (up to tens of thousands); the YOLO count does not stop those (density-definition B has the largest RMSE of the six: 4,263).
4. **The count helps when it is about right and does little or hurts when it is far too low.** Median error as a share of the truth falls by 23–60% when YOLO is within 60–150% of the truth (150 images) and is a few points worse when it is far too low (249 images). With reasoning the damage from a wrong count is smaller than with direct answers.
5. **Direct answers copy the number; reasoning treats it as a reference.** In 5-shot B, 48% of direct answers lie within 10% of YOLO's count, against 24% of reasoning answers (A runs: 6–14% by chance). The reasoning notes about half the time that the count is too low and, when it does, answers about 3–4 times higher.
6. **The count changes how the model reasons:** shorter reasoning that is cut by the budget less often (81 → 66%, 67 → 50%, 77 → 54%), and a switch from listing people one by one (57% → 38%) to adjusting a number ("I'll go with N": 34% → 58%).
7. **On the biggest crowds, a YOLO count that is far too low still pulls reasoning down in 2 of 3 conditions** (5-shot, density definition; the 32 images per condition that the first run had cut at 300, where the uncapped median count of 450 is still about half the true median of 852).

## 2. Headline Metrics, Same 400 Images

| Condition | Run | Density acc. % | F1 % | Recall L / M / H % | Median AE | MAE w/o top 1% | MAE | RMSE | Bias |
|---|---|---|---|---|---|---|---|---|---|
| 5-shot | Direct A | 77.50 | 78.35 | 78 / 54 / 84 | 40.0 | 147.3 | 226.5 | 904.6 | +11.7 |
| | Direct B | 71.25 | 72.85 | 67 / 52 / 78 | 34.5 | 167.8 | 312.9 | 2,035.9 | −55.5 |
| | **CoT A** | 81.00 | 80.67 | 75 / 49 / 92 | 69.5 | 208.3 | 324.0 | 1,349.5 | +175.8 |
| | **CoT B** | 80.75 | 80.37 | 71 / 48 / 92 | 42.5 | 163.7 | 203.1 | 574.3 | −69.1 |
| Zero-shot | Direct A | 74.25 | 70.45 | 33 / 23 / 98 | 35.0 | 125.7 | 163.2 | 513.9 | −61.0 |
| | Direct B | 74.00 | 69.88 | 29 / 23 / 98 | 27.0 | 131.0 | 210.7 | 899.0 | −43.3 |
| | **CoT A** | 76.75 | 72.42 | 53 / 18 / 99 | 44.0 | 189.3 | 286.5 | 1,233.8 | +25.3 |
| | **CoT B** | 76.75 | 74.02 | 47 / 27 / 98 | 35.5 | 185.1 | 417.8 | 2,819.8 | +231.3 |
| ZS + density def. | Direct A | 81.50 | 80.34 | 51 / 49 / 97 | 32.0 | 124.7 | 159.6 | 503.6 | −62.5 |
| | Direct B | 80.25 | 78.78 | 49 / 44 / 97 | 30.5 | 135.7 | 199.4 | 778.8 | −86.8 |
| | **CoT A** | 78.75 | 77.05 | 44 / 42 / 97 | 40.0 | 177.8 | 414.4 | 3,021.4 | +294.9 |
| | **CoT B** | 80.00 | 79.17 | 51 / 49 / 95 | 36.0 | 162.8 | 417.5 | 4,262.6 | +179.9 |

(CSV: `gemma4CoTyolo_metrics.csv`.) Per-class recall moves in no consistent direction between A and B (Low 75 → 71, 53 → 47, 44 → 51; Medium 49 → 48, 18 → 27, 42 → 49).

![accuracy](gemma4CoTyolo_fig1_accuracy.png)

## 3. Paired A-vs-B Tests (same images)

| Condition | Mode | Density: right only in A / only in B | McNemar p | Image closer to truth: A / B | Wilcoxon p (abs. error) |
|---|---|---|---|---|---|
| 5-shot | **CoT** | 24 / 23 | 1.0 | 40% / **56%** | 0.0006 |
| | Direct | **43** / 18 | **0.0019** | **44%** / 39% | 0.09 |
| Zero-shot | **CoT** | 16 / 16 | 1.0 | 44% / **51%** | 0.025 |
| | Direct | 4 / 3 | 1.0 | 39% / 39% | 0.22 |
| ZS + density def. | **CoT** | 15 / 20 | 0.50 | **48%** / 46% | 0.87 |
| | Direct | 8 / 3 | 0.23 | **45%** / 36% | 0.15 |

With reasoning, the answer with the YOLO count is closer to the truth in more images than the one without it (56% vs 40%, 51% vs 44%) in two conditions and about level in the third. With direct answers it is closer in fewer images (39% vs 44%; 36% vs 45%) or level.

![counting error](gemma4CoTyolo_fig2_counting_error.png)

## 4. Why: Quality of the YOLO Count

Median error as a percentage of the true count, by how close the YOLO count was (CSV: `gemma4CoTyolo_by_yolo_quality.csv`; one image had a YOLO count above 150% of the truth and is left out):

| Condition | Mode | YOLO about right (150 images) A → B | YOLO far too low, below 60% of truth (249 images) A → B |
|---|---|---|---|
| 5-shot | CoT | 43.4 → **17.2** | 44.7 → 46.5 |
| | Direct | 25.2 → **15.0** | 37.8 → **47.6** |
| Zero-shot | CoT | 28.4 → **16.5** | 39.1 → 41.3 |
| | Direct | 25.6 → **14.2** | 31.7 → 36.7 |
| ZS + density def. | CoT | 21.2 → **16.3** | 36.4 → 40.2 |
| | Direct | 24.0 → **14.8** | 29.4 → 37.3 |

When the count is about right it cuts the typical error by 23–60%, in both modes. When it is far too low, direct answers get worse by 5 to 10 points, reasoning by 2 to 4. Net effect: for the 62% of images where YOLO is far too low, the model is dragged down a bit; for most of the rest, where it is right, it gains a lot. The net gain appears only in the robust measures because the 249 bad-count images carry the large errors.

![by yolo quality](gemma4CoTyolo_fig3_by_yolo_quality.png)

## 5. Anchoring: Direct Answers Copy, Reasoning Revises

Share of the answers within 10% of the YOLO count (and median ratio answer / YOLO count; CSV: `gemma4CoTyolo_anchoring.csv`):

| Condition | Direct A (no YOLO) | Direct B | CoT A (no YOLO) | CoT B |
|---|---|---|---|---|
| 5-shot | 11.8% (2.1) | **47.5%** (1.1) | 6.0% (2.9) | 24.2% (2.0) |
| Zero-shot | 13.5% (1.6) | 32.0% (1.4) | 10.8% (1.7) | 29.5% (1.6) |
| ZS + density def. | 12.5% (1.7) | 33.5% (1.4) | 9.2% (2.3) | 32.2% (1.5) |

The A rows show what happens by chance: because YOLO undercounts most images, the model's own answers are 1.6–2.9 times YOLO's. In **5-shot B with direct answers the median ratio falls to 1.1, i.e. the answer is the YOLO number**; that is where the direct answers hurt. Reasoning in the same condition keeps a ratio of 2.0: it consults the number and then moves away from it, mostly upward (scatter below). The exact copy of the YOLO number is more frequent with reasoning (14–20% vs 7–11%), probably because the reasoning agrees with it for small crowds.

![anchoring](gemma4CoTyolo_fig4_anchoring.png)

![answer vs yolo](gemma4CoTyolo_fig5_answer_vs_yolo.png)

**The biggest crowds (the 32 images per condition that the first YOLO run had cut at 300; median true count 852, median uncapped YOLO count 450).** Median answer divided by the true count (1.0 = exact):

| Condition | Direct A | Direct B | CoT A | CoT B |
|---|---|---|---|---|
| 5-shot | 0.66 | **0.70** | 1.06 | **0.74** |
| Zero-shot | 0.59 | 0.79 | 0.74 | 0.77 |
| ZS + density def. | 0.62 | 0.74 | 1.09 | 0.74 |

With the uncapped count, direct answers on these crowds move towards the truth in all three conditions (the capped count used to pull 5-shot direct B down to 0.41). Reasoning without the count is still the closest to the truth in 5-shot and the density-definition condition (ratios about 1.1): it can estimate a big crowd on its own and is held back when the number it is handed is still far too low. With only 32 images per cell this is an indication, not a test.

![capped](gemma4CoTyolo_fig6_capped_crowds.png)

## 6. What the Reasoning Says About the YOLO Count

In 88–89% of the B traces the reasoning mentions the YOLO count (0–1% of the A traces, which never saw it). It is treated as a reference, almost never ignored: only 0–2% of the traces say they will ignore it and 18–22% say they will use it as a starting point. Keyword counts on the sentences that mention it (figure below):

| | 5-shot B | Zero-shot B | ZS + def. B |
|---|---|---|---|
| Says it is too low / unreliable / capped | 41% | 35% | 33% |
| Says it matches / is reasonable | 26% | 32% | 31% |
| **When the count really is far too low (<60% of truth): says it is low** | **50%** | **48%** | **42%** |
| When the count is not far too low: says it is low | 26% | 15% | 17% |
| When the count is within 20% of truth: says it matches | 45% | 50% | 56% |
| Median answer / YOLO when the reasoning says it is low, otherwise | 2.9 vs 1.4 | 3.8 vs 1.2 | 3.3 vs 1.2 |

The model **does notice an undercount, but only about half the time**, and when it notices it raises its answer to about 3–4 times the YOLO count. This is the mechanism behind Section 5. Examples of what it writes: "The YOLO predicted count is 9, which is extremely low and clearly misses most of the crowd"; "Usually, in these tasks, if the YOLO count is given, it's a starting point."

![does it notice](gemma4CoTyolo_fig8_does_it_notice.png)

## 7. How the YOLO Count Changes the Reasoning Itself

| Condition | Exp. | Cut by budget | Mean reasoning tokens | Lists people one by one | Estimates / picks a number | Says "I'll go with N" | Recount phrases per trace |
|---|---|---|---|---|---|---|---|
| 5-shot | A | 81% | 1,955 | 49% | 30% | 42% | 3.9 |
| | B | 66% | 1,849 | 36% | 40% | 55% | 4.0 |
| Zero-shot | A | 67% | 1,782 | 74% | 16% | 23% | 1.5 |
| | B | 50% | 1,668 | 38% | 44% | 62% | 3.3 |
| ZS + density def. | A | 77% | 1,886 | 50% | 25% | 38% | 2.6 |
| | B | 54% | 1,686 | 38% | 39% | 56% | 3.0 |

Without the count the model counts people one by one, runs into the budget and then guesses; with it, the model has a number to start from, so it adjusts that number (estimation, "I'll go with N") and finishes more often by itself (paired tests: the share cut by the budget and the reasoning length both drop, p ≤ 0.001 in all three conditions). That also explains the better typical error with reasoning: fewer answers are artifacts of a cut-off list. The model does not trade this for fewer recounts (they stay the same or increase).

![reasoning](gemma4CoTyolo_fig7_reasoning_behaviour.png)

## 8. Interaction: Reasoning Neutralises the YOLO Penalty

| Condition | CoT gain over direct, no YOLO (A) | CoT gain over direct, with YOLO (B) |
|---|---|---|
| 5-shot | +3.50 points | **+9.50 points** (p < 1e-4) |
| Zero-shot | +2.50 | +2.75 |
| ZS + density def. | −2.75 | −0.25 |

The larger gain with the YOLO count (in 5-shot) is not that reasoning uses the count better; it is that the direct 5-shot B answers were damaged by the count (71.25% against 77.5% without it) and reasoning repairs that, ending at the same level as without it (80.75% vs 81.0%).

## 9. Conclusions for the Write-Up

1. For this model **the YOLO count is not a free improvement in either mode.** It does not raise density accuracy; with direct answers it can lower it (5-shot: −6.3 points, p = 0.0019).
2. **Reasoning changes how the count is used:** the model treats it as a reference, flags it as too low about half the time when it is, and revises upward, so the typical counting error improves with the count under reasoning (median −4 to −27 people; mean without the top 1% of errors −2 to −21%), while without reasoning that mean error gets worse (+4 to +14%).
3. The benefit comes from the images where YOLO is about right (150 of 400); it is cancelled where YOLO is far too low, which includes most of the largest crowds even without the 300 limit.
4. **Do not read the plain mean error or RMSE of the reasoning runs** for this comparison (runaway counts dominate them).

## 10. Caveats

Sampled decoding: A and B reasoning runs are different random draws, so one-point differences are noise (400 images; 95% interval about ±4 points on an accuracy). One run per condition. The A/B difference also includes the extra prompt line, not just the number. The "YOLO is low" labels come from keyword matching on the sentences that mention YOLO. The big-crowd cells have 32 images each. The B answers for the 32 images whose YOLO count changed come from a later run on a different GPU (RunPod A40 instead of A100).
