# Gemma 3 (4B) — Zero-Shot Experiment B: Density-Definition Prompt Test

**Status:** Complete on the full 1600-image test set. Result: a severe, highly significant density degradation — worse even than Experiment A's already-severe collapse.

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones.

---

## 1. Headline Results

| Metric | Old Prompt | New Prompt (with definition) |
|---|---|---|
| MAE | 222.54 | 232.01 |
| RMSE | 867.36 | 910.75 |
| Density Accuracy | **64.62%** | **37.31%** |
| Density F1 | 63.23% | 36.19% |

---

## 2. Density: The Collapse From Experiment A Deepens Further

| Density | Old Prompt Recall | New Prompt Recall |
|---|---|---|
| Low | 1.8% | **0.0%** |
| Medium | 67.0% | **94.0%** |
| High | 77.0% | **28.3%** |

Predicted-density distribution collapsed almost entirely to two categories: 1,278 of 1,600 predictions (79.9%) are "Medium," 322 are "High," and **zero are "Low."** McNemar's exact test on the flips (90 wrong→correct, 527 correct→wrong): **p = 4.3×10⁻⁷⁶** — an even more extreme result than Experiment A's already-overwhelming p = 1.1×10⁻⁵⁶, and the single most statistically extreme result anywhere in this project's density-definition study.

---

## 3. Answering the Question This Run Was Meant to Test

Before this run, the open question was whether a concrete YOLO count might counteract the Medium-over-triggering seen in Experiment A — a very large detected count being hard to reconcile with "Medium." **The data says no: the collapse gets worse, not better, with the YOLO count present.** Substitution rate stayed low and essentially unchanged (0.8% vs. Experiment A's context of similarly minimal reliance), meaning Gemma is not simply substituting the YOLO count in place of its own count judgment — the density-collapse mechanism appears to operate independently of how much the model leans on YOLO numerically.

---

## 4. Counting: Small but Statistically Significant Change

MAE increases slightly (222.54 → 232.01); a paired test confirms this is a real, if practically minor, effect (Wilcoxon p = 4.7×10⁻⁶) — consistent with a broad, small, systematic shift across many images from the longer prompt, similar in character to the tiny-but-significant counting shifts observed in the other two models' density-definition tests.

---

## 5. Interpretation

This result extends and reinforces Experiment A's finding rather than complicating it: the density definition's mismatch with Gemma's own internal (and apparently better-calibrated) sense of the Medium/High boundary is not something the presence of auxiliary detector information corrects — if anything, the longer combined prompt (definition + YOLO block) pushes the collapse further, with Low-density recognition disappearing entirely. Combined with Experiment A, this gives a consistent, replicated picture across both YOLO conditions: the definition is actively harmful for this model, not just under one specific prompt configuration.

---

## 6. Status

This completes the density-definition study for Gemma, and for all three models overall. See `DensityDef_CrossModel_Synthesis.md` for the full cross-model comparison and recommendation.
