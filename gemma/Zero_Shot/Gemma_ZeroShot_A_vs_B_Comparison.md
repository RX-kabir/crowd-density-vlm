# Gemma 3 (4B) — Zero-Shot: Findings & Comparison (Experiment A vs. B)

**Status:** Both zero-shot experiments complete on the full 1600-image JHU-CROWD++ test set. This completes zero-shot coverage for all three models (Qwen2.5-VL-3B, LLaVA-Interleave-0.5B, Gemma 3 4B).

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones. With the new counts the A-vs-B counting difference moved from not significant (p = 0.216) to borderline (p = 0.028), so Sections 2 and 7 were rewritten.

---

## 1. Headline Results

**Counting**

| Metric | Experiment A (no YOLO) | Experiment B (with YOLO) |
|---|---|---|
| MAE | 332.24 | 222.54 |
| RMSE | 2687.40 | 867.36 |
| MAPE | 61.82% | 55.78% |
| Valid predictions | 1599 / 1600 | **1600 / 1600** |

**Density classification**

| Metric | Experiment A | Experiment B |
|---|---|---|
| Accuracy | 64.69% | 64.62% |
| Precision | 77.01% | 77.68% |
| Recall | 64.69% | 64.62% |
| F1-score | 63.17% | 63.23% |

Density metrics are essentially unchanged between conditions — accuracy differs by a single image.

---

## 2. Central Finding: the Counting Improvement Is Small and Borderline

Paired comparison of absolute error (n=1599, after excluding the one image unparseable in Experiment A): **Wilcoxon signed-rank p = 0.028; paired t-test p = 0.059.** One is just under the conventional 0.05 threshold and the other just over it.

This is by far the weakest A→B effect of the three small open models, whose other comparisons reach p-values as extreme as 10⁻⁶⁷. The mechanism is directly visible in Section 3: with only 1.3% of predictions exactly matching the YOLO count, there is no substitution effect to drive a large, systematic shift. The lower raw MAE in Experiment B is weak evidence that the YOLO count helps Gemma in the zero-shot setting, not a firm result.

---

## 3. Mechanism: Gemma Remains Almost Entirely Independent of the YOLO Count

**Only 21 of 1600 predictions (1.3%) exactly match the YOLO count given** — even lower than Gemma's own 5-shot Experiment B rate (1.8%). This is a striking contrast with the other two models' zero-shot Experiment B behavior: LLaVA reached 95.8% exact YOLO-echo, Qwen reached 47.1%. Across both prompting conditions tested, Gemma consistently does not lean on the auxiliary count as an anchor the way the other two models do.

---

## 4. Density-Stratified Counting Error

| Density | Exp. A — MAE / Bias | Exp. B — MAE / Bias |
|---|---|---|
| Low (0) | 24.4 / −19.4 | 30.6 / −28.4 |
| Medium (1) | 70.8 / −63.7 | 72.9 / −69.0 |
| High (2) | 474.2 / −50.4 | 307.0 / −249.6 |

High-density MAE improves substantially in raw terms (474.2 → 307.0), but per Section 2 the paired tests put this effect only at the edge of significance. Bias becomes more negative (more undercounting) at every density level in B, a small directional pull toward YOLO's own undercounting tendency, consistent with the low but non-zero engagement implied by the 1.3% echo rate.

---

## 5. Correlation With Ground Truth

| Condition | Pearson r | Spearman ρ |
|---|---|---|
| Experiment A | 0.379 | 0.854 |
| Experiment B | 0.228 | 0.833 |

Both correlation measures are essentially similar to (Spearman) or lower than (Pearson) Experiment A's — again consistent with the YOLO count not meaningfully changing the model's underlying behavior.

---

## 6. A Recurring Anomaly, Now Confirmed Eight Times

Test image 3411 (true count 105) again produced **the identical extreme prediction of 21,482** — the same value now observed in all four of this project's Qwen and Gemma conditions (5-shot A, 5-shot B, zero-shot A, zero-shot B), for both models, with an accurate YOLO count (110) provided and evidently ignored in both Gemma runs. This is the single largest error in this run by a wide margin and is now one of the most robust, independently-reproduced qualitative findings in the entire project — strong evidence of a fixed property of this specific image rather than of any model, prompt, or auxiliary input.

**Other worst-case examples (Experiment B):**

| test_filename | true count | predicted | YOLO count | abs. error |
|---|---|---|---|---|
| 3411 | 105 | 21,482 | 110 | 21,377 |
| 814 | 8,994 | 35 | 6 | 8,959 |
| 212 | 9,059 | 300 | 1 | 8,759 |
| 3178 | 7,560 | 12 | 9 | 7,548 |
| 4159 | 6,210 | 75 | 55 | 6,135 |

Aside from 3411, the remaining largest errors are severe undercounts on extremely dense scenes, loosely tracking (though not exactly matching) the also-severely-undercounting YOLO input.

---

## 7. Interpretation

Gemma's zero-shot behavior is consistent across both experimental conditions in a way none of the other model/condition combinations in this project have shown: response reliability stays near-perfect, density judgment is essentially unaffected by the auxiliary count, and — critically — the model does not substitute the YOLO number for its own judgment to any meaningful degree. The counting improvement in Experiment B is small and only borderline (Wilcoxon p = 0.028, t-test p = 0.059), which is itself an important, honest finding: it suggests that "auxiliary information significantly helps" is not a universal property even within a single model family, but depends on how much the model actually engages with that information — and Gemma, across every condition tested in this project, engages with it the least.

---

## 8. Status

**Zero-shot experiments are now complete for all three models.** Combined with the completed 5-shot experiments, this gives a full 2×2×3 design (prompting strategy × YOLO condition × model) for the final cross-model synthesis. The VisDrone-mismatched-YOLO robustness check remains pending for all three models under the 5-shot condition.
