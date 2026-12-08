# Gemma 4 12B — Chain of Thought With and Without the YOLO Count (Experiment A vs B)

**Question:** what changes when the prompt includes the YOLO detector's count (Experiment B) compared with the image alone (Experiment A), when the model **reasons first** — and is that the same as what happens with direct answers?

**Data:** the six chain-of-thought runs on the fixed 400-image subset (5-shot, zero-shot, zero-shot + density definition; each A and B), compared **image by image** with each other, and with the direct-answer runs restricted to the same 400 images. Same decoding as in [`Gemma4_ChainOfThought_Findings.md`](Gemma4_ChainOfThought_Findings.md) (sampled, 2,048-token reasoning budget). Because the decoding is sampled, an A-vs-B difference of about one accuracy point is within noise. Figures: `gemma4CoTyolo_fig1..8_*.png`; tables as CSV: `gemma4CoTyolo_*.csv` (same folder).

**What the YOLO count is worth on these 400 images:** YOLO alone has MAE 276.5 and median error 53. It is within 20% of the truth for only **18%** of the images and below 60% of the truth for **264 of 400 (66%)**; it is capped at 300 people (32 images are exactly 300 while the true count is above 300; 103 images have more than 300 people). So the count is a useful hint for roughly a third of the images and a misleading one for the rest.

---

## 1. Summary

1. **Density accuracy: the YOLO count changes nothing with reasoning** (±1.25 points, McNemar p of about 0.5 or higher in all three conditions, as many images won as lost). **With direct answers it hurt** in 5-shot (77.5% → 71.25%, p = 0.0015). Reasoning removes that penalty.
2. **Typical counting error: the sign flips.** With reasoning, the YOLO count lowers the median error (70 → 44, 44 → 36, 40 → 36 people) and the mean error without the largest 1% of errors (−21%, −12%, −7%). With direct answers it does the opposite (that mean error +24%, +7%, +12%; median error flat or only slightly better).
3. **Mean error and RMSE do not show it** because a few runaway counts dominate them (up to tens of thousands); the YOLO count does not stop those (zero-shot B has the largest RMSE of the six: 2,811).
4. **The count helps when it is about right and does little or hurts when it is far too low.** Median error as a share of the truth falls by 23–64% when YOLO is within 60–150% of the truth (135 images) and is flat or a few points worse when it is far too low (264 images). With reasoning the damage from a wrong count is smaller than with direct answers.
5. **Direct answers copy the number; reasoning treats it as a reference.** In 5-shot B, 45% of direct answers lie within 10% of YOLO's count, against 22% of reasoning answers (A runs: 6–10% by chance). The reasoning notes about half the time that the count is too low and, when it does, answers about 3–4 times higher.
6. **The count changes how the model reasons:** shorter reasoning that is cut by the budget less often (81 → 68%, 67 → 51%, 77 → 56%), and a switch from listing people one by one (57% → 38%) to adjusting a number ("I'll go with N": 34% → 58%).
7. **The cap of 300 still pulls the biggest crowds down in 2 of 3 conditions** (5-shot, density definition), even with reasoning (n = 32 images per condition).

## 2. Headline Metrics, Same 400 Images

| Condition | Run | Density acc. % | F1 % | Recall L / M / H % | Median AE | MAE w/o top 1% | MAE | RMSE | Bias |
|---|---|---|---|---|---|---|---|---|---|
| 5-shot | Direct A | 77.50 | 78.35 | 78 / 54 / 84 | 40.0 | 147.3 | 226.5 | 904.6 | +11.7 |
| | Direct B | 71.25 | 72.85 | 67 / 52 / 78 | 38.0 | 183.5 | 328.4 | 2,040.8 | −71.0 |
| | **CoT A** | 81.00 | 80.67 | 75 / 49 / 92 | 69.5 | 208.3 | 324.0 | 1,349.5 | +175.8 |
| | **CoT B** | 80.75 | 80.26 | 71 / 47 / 93 | 43.5 | 163.9 | 202.7 | 558.0 | −85.5 |
| Zero-shot | Direct A | 74.25 | 70.45 | 33 / 23 / 98 | 35.0 | 125.7 | 163.2 | 513.9 | −61.0 |
| | Direct B | 74.00 | 69.88 | 29 / 23 / 98 | 29.0 | 135.0 | 214.7 | 896.3 | −44.7 |
| | **CoT A** | 76.75 | 72.42 | 53 / 18 / 99 | 44.0 | 189.3 | 286.5 | 1,233.8 | +25.3 |
| | **CoT B** | 76.75 | 74.02 | 47 / 27 / 98 | 35.5 | 167.0 | 399.9 | 2,811.1 | +240.9 |
| ZS + density def. | Direct A | 81.50 | 80.34 | 51 / 49 / 97 | 32.0 | 124.7 | 159.6 | 503.6 | −62.5 |
| | Direct B | 80.25 | 78.78 | 49 / 44 / 97 | 31.0 | 140.0 | 203.6 | 778.6 | −90.3 |
| | **CoT A** | 78.75 | 77.05 | 44 / 42 / 97 | 40.0 | 177.8 | 414.4 | 3,021.4 | +294.9 |
| | **CoT B** | 80.00 | 79.17 | 51 / 49 / 95 | 36.0 | 165.5 | 420.2 | 4,261.8 | +207.3 |

(CSV: `gemma4CoTyolo_metrics.csv`.) Per-class recall moves in no consistent direction between A and B (Low 75 → 71, 53 → 47, 44 → 51; Medium 49 → 47, 18 → 27, 42 → 49).

![accuracy](gemma4CoTyolo_fig1_accuracy.png)

## 3. Paired A-vs-B Tests (same images)

| Condition | Mode | Density: right only in A / only in B | McNemar p | Image closer to truth: A / B | Wilcoxon p (abs. error) |
|---|---|---|---|---|---|
| 5-shot | **CoT** | 24 / 23 | 1.0 | 41% / **54%** | 0.008 |
| | Direct | **42** / 17 | **0.0015** | **47%** / 36% | 0.0008 |
| Zero-shot | **CoT** | 16 / 16 | 1.0 | 43% / **51%** | 0.011 |
| | Direct | 4 / 3 | 1.0 | 39% / 38% | 0.43 |
| ZS + density def. | **CoT** | 15 / 20 | 0.50 | **48%** / 45% | 0.78 |
| | Direct | 8 / 3 | 0.23 | **46%** / 34% | 0.028 |

With reasoning, the answer with the YOLO count is closer to the truth in more images than the one without it (54% vs 41%, 51% vs 43%) in two conditions and about level in the third. With direct answers it is closer in fewer images (36% vs 47%; 34% vs 46%) or level.

![counting error](gemma4CoTyolo_fig2_counting_error.png)

## 4. Why: Quality of the YOLO Count

Median error as a percentage of the true count, by how close the YOLO count was (CSV: `gemma4CoTyolo_by_yolo_quality.csv`; one image had a YOLO count above 150% of the truth and is left out):

| Condition | Mode | YOLO about right (135 images) A → B | YOLO far too low, below 60% of truth (264 images) A → B |
|---|---|---|---|
| 5-shot | CoT | 46.6 → **16.8** | 44.2 → 47.2 |
| | Direct | 24.4 → **14.4** | 36.5 → **49.2** |
| Zero-shot | CoT | 23.3 → **16.3** | 39.5 → 39.4 |
| | Direct | 24.4 → **14.3** | 31.8 → 36.6 |
| ZS + density def. | CoT | 20.0 → **15.4** | 35.9 → 39.1 |
| | Direct | 21.7 → **14.4** | 29.9 → 37.3 |

When the count is about right it cuts the typical error by 23–64%, in both modes. When it is far too low, direct answers get worse by 5 to 13 points, reasoning by 0 to 3. Net effect: for the two thirds of images where YOLO is far too low, the model is dragged down a bit; for the one third where it is right, it gains a lot. The net gain appears only in the robust measures because the 264 bad-count images carry the large errors.

![by yolo quality](gemma4CoTyolo_fig3_by_yolo_quality.png)

## 5. Anchoring: Direct Answers Copy, Reasoning Revises

Share of the answers within 10% of the YOLO count (and median ratio answer / YOLO count; CSV: `gemma4CoTyolo_anchoring.csv`):

| Condition | Direct A (no YOLO) | Direct B | CoT A (no YOLO) | CoT B |
|---|---|---|---|---|
| 5-shot | 10.0% (2.2) | **44.8%** (1.1) | 6.2% (3.0) | 21.5% (2.1) |
| Zero-shot | 12.8% (1.7) | 28.5% (1.5) | 10.0% (1.9) | 25.5% (1.8) |
| ZS + density def. | 11.5% (1.7) | 29.5% (1.5) | 9.2% (2.4) | 27.5% (1.7) |

The A rows show what happens by chance: because YOLO undercounts most images, the model's own answers are 1.7–3 times YOLO's. In **5-shot B with direct answers the median ratio falls to 1.1, i.e. the answer is the YOLO number**; that is where the direct answers hurt. Reasoning in the same condition keeps a ratio of 2.1: it consults the number and then moves away from it, mostly upward (scatter below). The exact copy of the YOLO number is more frequent with reasoning (12–16% vs 5–8%), probably because the reasoning agrees with it for small crowds.

![anchoring](gemma4CoTyolo_fig4_anchoring.png)

![answer vs yolo](gemma4CoTyolo_fig5_answer_vs_yolo.png)

**The biggest crowds (YOLO capped at 300, true count above 300; 32 images per condition, median true count 852).** Median answer divided by the true count (1.0 = exact):

| Condition | Direct A | Direct B | CoT A | CoT B |
|---|---|---|---|---|
| 5-shot | 0.66 | **0.41** | 1.06 | **0.57** |
| Zero-shot | 0.59 | 0.68 | 0.74 | 0.91 |
| ZS + density def. | 0.62 | 0.66 | 1.09 | 0.76 |

With the YOLO count the biggest crowds are pulled down in 5-shot (both modes) and in the density-definition condition with reasoning, up in zero-shot. Reasoning without the count is the closest to the truth here (ratios about 1.0), which suggests it can estimate a big crowd on its own and is held back when it is handed a capped number. With only 32 images per cell this is an indication, not a test.

![capped](gemma4CoTyolo_fig6_capped_crowds.png)

## 6. What the Reasoning Says About the YOLO Count

In 88–89% of the B traces the reasoning mentions the YOLO count (0–1% of the A traces, which never saw it). It is treated as a reference, never ignored: only 0–1% of the traces say they will ignore it and 15–19% say they will use it as a starting point. Keyword counts on the sentences that mention it (figure below):

| | 5-shot B | Zero-shot B | ZS + def. B |
|---|---|---|---|
| Says it is too low / unreliable / capped | 42% | 38% | 35% |
| Says it matches / is reasonable | 23% | 30% | 26% |
| **When the count really is far too low (<60% of truth): says it is low** | **51%** | **50%** | **45%** |
| When the count is not far too low: says it is low | 25% | 14% | 13% |
| When the count is within 20% of truth: says it matches | 41% | 47% | 49% |
| Median answer / YOLO when the reasoning says it is low, otherwise | 2.9 vs 1.5 | 4.0 vs 1.2 | 3.7 vs 1.2 |

The model **does notice an undercount, but only about half the time**, and when it notices it raises its answer to 3–4 times the YOLO count. This is the mechanism behind Section 5. Examples of what it writes: "The YOLO predicted count is 9, which is extremely low and clearly misses most of the crowd"; "Usually, in these tasks, if the YOLO count is given, it's a starting point."

![does it notice](gemma4CoTyolo_fig8_does_it_notice.png)

## 7. How the YOLO Count Changes the Reasoning Itself

| Condition | Exp. | Cut by budget | Mean reasoning tokens | Lists people one by one | Estimates / picks a number | Says "I'll go with N" | Recount phrases per trace |
|---|---|---|---|---|---|---|---|
| 5-shot | A | 81% | 1,955 | 49% | 30% | 42% | 3.9 |
| | B | 68% | 1,862 | 37% | 40% | 55% | 4.2 |
| Zero-shot | A | 67% | 1,782 | 74% | 16% | 23% | 1.5 |
| | B | 51% | 1,686 | 39% | 44% | 62% | 3.3 |
| ZS + density def. | A | 77% | 1,886 | 50% | 25% | 38% | 2.6 |
| | B | 56% | 1,711 | 39% | 39% | 57% | 3.0 |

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

1. For this model **the YOLO count is not a free improvement in either mode.** It does not raise density accuracy; with direct answers it can lower it (5-shot: −6.3 points, p = 0.0015).
2. **Reasoning changes how the count is used:** the model treats it as a reference, flags it as too low about half the time when it is, and revises upward, so the typical counting error improves with the count under reasoning (median −4 to −26 people; mean without the top 1% of errors −7 to −21%) and gets worse without reasoning.
3. The benefit comes from the third of images where YOLO is about right; it is cancelled where YOLO is far too low, and the cap at 300 still pulls the largest crowds down.
4. **Do not read the plain mean error or RMSE of the reasoning runs** for this comparison (runaway counts dominate them).

## 10. Caveats

Sampled decoding: A and B reasoning runs are different random draws, so one-point differences are noise (400 images; 95% interval about ±4 points on an accuracy). One run per condition. The A/B difference also includes the extra prompt line, not just the number. The "YOLO is low" labels come from keyword matching on the sentences that mention YOLO. The capped-crowd cells have 32 images each. The YOLO cap itself (max 300 detections) has not been re-run with a higher limit.
