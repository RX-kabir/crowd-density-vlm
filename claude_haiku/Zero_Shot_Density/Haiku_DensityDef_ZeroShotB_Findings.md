# Claude Haiku 5.5 — Zero-Shot Experiment B: Density-Definition Prompt Test

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image; uncapped, YOLO alone is MAE 223.84, RMSE 710.56, MAPE 48.98%. The 133 images whose YOLO count changed were asked again with the same model and settings and their answers replaced; the other 1,467 answers are the original ones, and the Experiment B figures here are the new ones. Claude is not deterministic: of 20 unchanged images re-asked as a check in this condition, 5 returned the same count. GPT-6.1 Terra's changed images were re-asked in the same way, and its B figures quoted here are the new ones.

**Status:** Complete on the full 1600-image JHU-CROWD++ test set. No support examples. The prompt is the zero-shot Experiment B prompt (YOLO-predicted count given for the test image) with the same single change as in Experiment A: the bare density labels are replaced by an explicit visual definition of Low / Medium / High ("judge by how visually packed the crowd appears, not by exact count"). Wording identical to the Qwen, LLaVA, Gemma and GPT density-definition experiments. `claude-haiku-5-5`, Anthropic Messages API (Message Batches), adaptive thinking, effort **medium**, 512 px images. Sampling parameters cannot be set on this model, so this is a single non-deterministic run (see Section 5).

The comparison baseline is Claude's own zero-shot Experiment B with the original bare-label prompt (`../Zero_Shot/Haiku_ZeroShot_B_Findings.md`). The matching test without the YOLO count is in `Haiku_DensityDef_ZeroShotA_Findings.md`.

---

## 1. Headline Results

| Metric | Old prompt (bare labels) | New prompt (with definitions) |
|---|---|---|
| MAE | 220.62 | **206.24** |
| RMSE | 1367.09 | **1169.95** |
| MAPE | 41.26% | **36.75%** |
| Density accuracy | 70.31% | **75.44%** |
| Density precision | 70.04% | 78.58% |
| Density recall | 70.31% | 75.44% |
| Density F1 | 65.97% | **74.55%** |
| Pearson r / Spearman ρ | 0.555 / 0.900 | 0.539 / 0.889 |
| Valid predictions | 1600 / 1600 | 1600 / 1600 |

Density classification improves clearly (+5.1 points accuracy, +8.6 points F1) and counting error falls slightly (MAE −6.5%, MAPE 41.3% → 36.8%), although the counting difference is not supported by the paired tests (Section 3).

**Against the YOLO baseline** (MAE 223.84, RMSE 710.56, MAPE 48.98%): the new-prompt Experiment B beats it on MAE and MAPE but not on RMSE (1169.95), as the old-prompt B did.

**Against Claude's 5-shot Experiment B** (MAE 210.94, RMSE 1096.75, MAPE 42.73%, density 71.38%): the zero-shot definition run has the lower MAE and MAPE, a higher density accuracy (75.44% vs 71.38%; McNemar: 198 images right only here, 133 only in 5-shot, p = 4×10⁻⁴) and a higher RMSE. Its absolute error is lower on 766 images and higher on 587 (Wilcoxon p = 2×10⁻¹²). A written definition without examples is therefore at least as good as five labelled examples on this model.

**Against the other models' density-definition Experiment B runs (accuracy, old → new prompt):**

| Model | Old prompt | New prompt | Outcome |
|---|---|---|---|
| Qwen2.5-VL-3B | 65.81% | 66.69% | not significant |
| LLaVA-Interleave-0.5B | 14.56% | 14.21% | small, significant decline |
| Gemma 3 (4B) | 64.62% | 37.31% | severe, highly significant decline |
| GPT-6.1 Terra | 76.25% | 79.62% | significant improvement |
| **Claude Haiku 5.5** | **70.31%** | **75.44%** | **significant improvement (McNemar p = 1.1×10⁻⁷)** |

Claude is the second model, after GPT, for which the definition helps in *both* experiments with statistical support — and again with the largest gain (+5.1 points; GPT +3.4). In this condition Claude's counting is better than every open model's on MAE (206.24 vs 217–242) but worse on RMSE (1169.95 vs 651–911), and its MAPE (36.75%) is second only to GPT's (36.13%). Caveat: Claude differs from the open models in scale, architecture, serving and in running with adaptive thinking, and — unlike the open-source runs — it is not deterministic.

---

## 2. Density Classification: Same Pattern as Experiment A — Large Gains on Medium and Low

Per-class recall:

| Density | n | Old prompt | New prompt |
|---|---|---|---|
| Low | 222 | 15.8% (35) | **26.1%** (58) |
| Medium | 315 | 23.8% (75) | **59.7%** (188) |
| High | 1063 | **95.5%** (1015) | 90.4% (961) |

Confusion matrix, new prompt (rows = ground truth, columns = predicted):

| | Pred Low | Pred Medium | Pred High |
|---|---|---|---|
| **True Low** | 58 | 150 | 14 |
| **True Medium** | 6 | 188 | 121 |
| **True High** | 4 | 98 | 961 |

Predicted-class shares: Low 4.2%, Medium 27.3%, High 68.5% (old prompt: 2.4% / 16.5% / 81.1%; truth: 13.9% / 19.7% / 66.4%). The share of "High" predictions is now almost exactly the true share, and the Medium share has overshot it (27.3% vs 19.7%). Accuracy of 75.44% (1207 / 1600) is far above the always-"High" baseline of 66.44% (binomial p = 6×10⁻¹⁵).

**Image-level tracking.** 280 density predictions changed between the two prompts: **160 images flipped from wrong to right and 78 from right to wrong** (McNemar's exact test p = 1.1×10⁻⁷). By true class:

| True class | Wrong → right | Right → wrong |
|---|---|---|
| Low | 26 | 3 |
| Medium | **121** | 8 |
| High | 13 | **67** |

The gain is on Medium (+121 / −8) and Low (+26 / −3), and is paid for on High (−67 / +13). The most frequent label change is High → Medium (219 images), followed by Medium → Low (29) and Medium → High (22): the model now assigns the Medium label far more readily — 98 High images are called Medium (old prompt: 47) — which is the cost of the rule. Remaining weaknesses: 121 of 315 Medium images (38%) are still called High, and 150 of 222 Low images (68%) are called Medium; the model calls 108 scenes sparser than the truth and 285 denser.

---

## 3. Counting: A Small Improvement That Is All in the Tail

| | Old prompt | New prompt |
|---|---|---|
| MAE | 220.62 | 206.24 |
| RMSE | 1367.09 | 1169.95 |
| MAPE | 41.26% | 36.75% |
| Mean signed error | −9.7 | −59.5 |

A paired comparison of absolute error finds no significant difference (**Wilcoxon p = 0.25, paired t-test p = 0.59**; the new prompt is better on 698 images, the old on 644, with 258 ties). The mean improves, but the typical image is barely affected: the median absolute error moves from 28.0 to 26.0, and the share within ±10% of the truth from 20.0% to 22.1%. The change in mean signed error from −10 to −60 means that predictions now lean further *below* the truth: 376 over-counts, 1160 under-counts, 64 exact.

| Density | n | MAE (new / old) | Bias (new / old) |
|---|---|---|---|
| Low (0) | 222 | 26.5 / 21.7 | −24.8 / −20.5 |
| Medium (1) | 315 | 59.6 / 101.9 | −55.0 / +2.9 |
| High (2) | 1063 | 287.2 / 297.4 | −68.1 / −11.2 |

By ground-truth count (new prompt):

| True count | n | MAE | Mean bias |
|---|---|---|---|
| 0–10 | 58 | 1.2 | +0.8 |
| 11–50 | 378 | 7.7 | −3.4 |
| 51–100 | 301 | 25.6 | −4.1 |
| 101–500 | 625 | 85.8 | −33.5 |
| 501–1,000 | 126 | 407.7 | −158.9 |
| 1,001+ | 112 | 1,913.7 | −462.8 |

Removing the 5 worst predictions lowers MAE from 206.24 to 156.41. Four predictions exceed 10,000 (old prompt: 5) and account for 21.7% of the total absolute error; without them MAE would be 161.94.

---

## 4. Use of the YOLO Count: Less Copying Than Before

| | Old prompt | New prompt |
|---|---|---|
| Exact echo of the YOLO count | 241 (15.1%) | **101 (6.3%)** |
| Within 10% of YOLO, not exact | 355 | 414 |
| Answers at or above the YOLO count | 93.1% | 89.2% |
| Median ratio, answer / YOLO count | 1.28× | 1.29× |
| Echo rate: Low / Medium / High images | 23.9 / 20.3 / 11.7% | 17.6 / 8.6 / 3.3% |
| YOLO ≥ 75% of truth (438 images): echo rate / MAE | 31.3% / 26.9 | 14.2% / 24.9 |
| YOLO < 25% of truth (372 images): echo rate / MAE | 4.8% / 691.4 | 3.8% / 646.8 |

Opposite to Qwen, where the longer prompt coincided with *more* YOLO substitution (47.1% → 57.7%), Claude copies the number less than half as often (15.1% → 6.3%) while still treating it as a floor (median answer 1.29× the YOLO count); its answer is closer to the YOLO count than the old-prompt answer on only 39% of images. On the 133 images whose count rose above 300 once the limit was removed, 97.0% of answers exceed 300 and 3.0% copy the YOLO count; MAE on them is 468.9 (old prompt: 424.2; YOLO itself: 591.6), and they contribute 18.9% of the total absolute error. On the 26 images with a YOLO count of zero the median answer is 20 (maximum 4,200) and MAE is 387.1.

---

## 5. Density-Definition A vs. B, and a Methodological Caveat

Within the density-definition prompt the YOLO count lowers the *mean* counting error — **MAE 278.39 (A) → 206.24 (B), −25.9%; RMSE 1845.96 → 1169.95, −36.6%** — but the paired test finds no difference in typical error (**Wilcoxon p = 0.48; paired t-test p = 0.029**; B has the lower error on 727 images, A on 734, 139 ties). The gain is a tail effect, as in the old-prompt zero-shot comparison, where B nevertheless was better on slightly more images. Density accuracy does not change significantly under this prompt (75.44% in B vs 76.38% in A: 59 images wrong → right, 74 right → wrong, p = 0.22).

The A→B counting gain is **smaller under the new prompt (−25.9%) than under the old prompt (−54.3%, 482.64 → 220.62)**, because the definition prompt already improved Experiment A (MAE 482.64 → 278.39) far more than B (220.62 → 206.24). Since only the density-label text changed, a prompt effect on counting is not expected mechanistically, and the large counting change in A in particular is a candidate for **run-to-run variation of a non-deterministic model** — and/or for the changed amount of thinking (Section 7). No repeat of either old-prompt run was made, so this cannot be settled with the present data. The density improvement is consistent in A and B and concentrated in two classes, which makes it the more credible finding, but its McNemar p-values do not include the model's own non-determinism.

---

## 6. Worst-Case Examples

| test_filename | true count | predicted | YOLO count | error |
|---|---|---|---|---|
| 212 | 9,059 | **45,000** | 1 | +35,941 |
| 4159 | 6,210 | 20,000 | 55 | +13,790 |
| 4279 | 2,308 | 14,000 | 25 | +11,692 |
| 3015 | 895 | 11,000 | 11 | +10,105 |
| 814 | 8,994 | **14** | 6 | −8,980 |
| 3178 | 7,560 | **12** | 9 | −7,548 |

The model overshoots by a large factor when YOLO is absurdly low (212, 4159, 4279, 3015), but in the two other cases with extreme under-counts (814, 3178) it *adopts* YOLO's near-zero count (14 for 6; 12 for 9). Image 3178 is a reversal: the old-prompt B run answered 2,000, now 12; 2203 improves (2,500 → 412, still an under-count). The largest prediction is 45,000 (old prompt: 45,000; zero-shot A: 87,412). **Test image 3411 (true 105; YOLO 110)** — the source of the identical prediction 21,482 in eight Qwen and Gemma conditions — is answered 125 (old: 118); the anomaly does not reproduce.

**Stock answers.** Rounding is lower than in A: 4.0% of predictions are multiples of 100 (old prompt: 4.4%); the most frequent values are 412 (54 times), 30 (36), 180 (31), 120 (29).

---

## 7. Reasoning and Cost

| Quantity | Old prompt | New prompt |
|---|---|---|
| Requests with a bare answer (output ≤ 15 tokens) | 79 (4.9%) | **628 (39.2%)** |
| Mean / median / max output tokens | 243 / 184 / 932 | 171 / 148 / 904 |
| Mean input tokens / request | 464 | 588 |
| Total input / output tokens | 741,734 / 389,115 | 940,134 / 274,009 |
| Cost at Batch prices ($0.05 / $0.25 per 1M tokens; Anthropic's published rates, to be verified) | ≈ $0.13 | ≈ **$0.12** |

As in Experiment A, the definition makes the model think far less: 39.2% of requests receive a bare answer (paired Wilcoxon on output length p ≈ 2×10⁻⁹⁰). Thinking is not reported separately, so output length is a proxy. Bare-answer requests concern larger crowds (median true count 197, against 74 for the others), are more often right on density (85.8% vs 68.7%) and echo the YOLO count less (3.5% vs 8.1%); their MAE is 233.7 against 188.5. Output length correlates negatively with the true count (ρ = −0.43) and with absolute error (ρ = −0.28), and is highest on Low and Medium scenes (mean 271 and 247 tokens against 128 for High). By output length: ≤ 150 tokens: n = 816, MAE 247.4, density accuracy 87.0%, echo rate 3.4%; 151–274: n = 385, MAE 153.7, accuracy 74.8%, echo 3.6%; above 274: n = 399, MAE 172.8, accuracy 52.4%, echo 14.8% (median true count 38). These are associations, not causal claims. All 1600 responses follow the bare format (960 with a single line break, 640 with a blank line); the verbose response seen once in Experiment A does not recur.

---

## 8. Interpretation

The density definition improves Claude Haiku 5.5's density classification in Experiment B as it did in A: accuracy rises from 70.31% to 75.44% and F1 from 65.97% to 74.55%, with the gain on Medium (recall 23.8% → 59.7%) and Low (15.8% → 26.1%) at the price of High (95.5% → 90.4%). The share of "High" predictions falls to 68.5%, almost exactly the true 66.4%. The effect is again independent of the YOLO number — the written definition does the same work with or without it (A: +4.8 points; B: +5.1) — and in this model it brings zero-shot density accuracy above Claude's 5-shot results.

Counting is a different matter. The mean error falls a little (MAE −6.5%, not significant), and the use of the YOLO count changes: exact echoes drop from 15.1% to 6.3%, the model keeps treating the number as a floor, and in two extreme cases it follows a near-zero count down. The accompanying drop in thinking (4.9% → 39.2% of bare answers) indicates that the longer prompt alters more of the model's behaviour than the density rule alone, which is why counting differences should not be attributed to the definition. Across the study Claude joins GPT as a model for which a written definition helps consistently in A and B, whereas Qwen's gain is small and unreliable, LLaVA backfires and Gemma is severely harmed; as for GPT, the likely reason is that the model's own implicit class boundary (a threshold placed too low under the bare-label prompt) was poor enough that an explicit rule helped.

---

## 9. Limitations

- Single, non-deterministic run, compared against a single old-prompt run; run-to-run variance was not measured on the full set (Section 5).
- The 133 re-asked answers come from a later batch than the other 1,467. Of 20 unchanged images re-asked as a check, only 5 returned the same count, so a single changed answer cannot be put down to the new YOLO count alone.
- Each McNemar p-value treats the two runs as fixed; it does not include the model's own sampling variation.
- Thinking effort is inferred from output length; the large shift in bare answers is an observation, not an explanation.
- Claude differs from the open models in scale, architecture, serving and use of adaptive thinking.
- Token prices are Anthropic's published figures and should be re-checked before being quoted.

---

## 10. Status

Density-definition Experiments A and B are both complete for Claude Haiku 5.5. **All six Claude conditions are now complete** (5-shot A/B, zero-shot A/B, density-definition A/B). The remaining step for this model is to add Claude (and GPT) to the final cross-model comparison and to the density-definition synthesis.
