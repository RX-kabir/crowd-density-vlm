# Fine-tuning for density classification: test-set results (1,600 images)

Each saved model was scored **once** on the 1,600 test images (the same images and labels as every prompted result). The models and the epoch were fixed before the test set was opened; no run was chosen or dropped by its test score, and every run of the pre-registered list is reported. Two further full-data Gemma seeds (1 and 2) were added afterwards, once the first full-data run showed a different class balance from the 25% runs, to find out whether more data helps; all three full-data seeds are reported, whatever they gave. Reproduce with `python -I finetune/comparison/test_analysis.py` (reads `*_test/preds_test.csv` in `../gemma3_4b/run_results/` and `../convnext/run_results/`; writes `test_results_per_run.csv` in this folder). Training details and validation results: [`Gemma3_4B_FineTune_Findings.md`](Gemma3_4B_FineTune_Findings.md).

**Check before scoring.** The saved models were reloaded and scored on holdout and official val first: all 48 holdout / official-val figures (accuracy and macro-F1, raw and prior-corrected, 12 runs) are identical to the training runs, so the test numbers belong to the models that were validated. Always answering High scores 66.44% on this set.

## Results (raw predictions, no prior correction)

| Model | Runs | Test accuracy % (mean, sd) | Macro-F1 % | Balanced acc. % | Recall Low / Medium / High % |
|---|---|---|---|---|---|
| Gemma 3 4B, not fine-tuned (same prompt) | 1 | 71.12 | 46.05 | 49.5 | 3 / 55 / 90 |
| Gemma 3 4B + LoRA, 25% of train data | 3 seeds | **81.46** (1.99) | 72.79 (3.55) | 71.1 | 55 / 67 / 91 |
| Gemma 3 4B + LoRA, all train data | 3 seeds | **82.48** (1.51) | 74.82 (0.51) | 74.0 | 62 / 70 / 91 |
| ConvNeXt-tiny (vision only), all train data | 5 seeds | **81.92** (0.58) | 72.89 (1.00) | 71.4 | 59 / 63 / 92 |
| ConvNeXt-tiny, 25% of train data | 3 seeds | 77.23 (1.28) | 65.25 (1.04) | 63.9 | 41 / 62 / 90 |

Per-run test accuracy (95% bootstrap interval half-width is about 1.9 points): Gemma 25%: 81.81, 83.25, 79.31 (seeds 0, 1, 2); Gemma all: 80.88, 82.69, 83.88 (seeds 0, 1, 2); ConvNeXt all: 82.62, 81.44, 82.00, 82.31, 81.25; ConvNeXt 25%: 76.12, 76.94, 78.62. All 15 runs beat always-High (66.44%, p < 1e-4).

## Against the prompted models (same 1,600 images)

| Model | Accuracy % | Macro-F1 % | Recall Low / Medium / High % |
|---|---|---|---|
| GPT-6.1 Terra, zero-shot + definition (best accuracy among all prompted) | 78.88 | 61.73 | 27 / 54 / 97 |
| Gemma 4 12B, zero-shot + definition | 78.56 | 64.72 | 41 / 44 / 96 |
| Claude Sonnet 5.5, zero-shot + definition (best macro-F1 among prompted, with Gemma 4 5-shot) | 78.12 | 70.75 | 52 / 77 / 84 |
| Gemma 4 12B, 5-shot | 76.50 | 70.06 | 69 / 63 / 82 |
| Gemma 3 4B, 5-shot (best prompted run of the model that was fine-tuned) | 69.00 | 47.47 | 7 / 60 / 85 |

Exact McNemar tests (raw predictions, uncorrected for the many comparisons) of each fine-tuned run against the three most accurate prompted results (GPT, Gemma 4, Sonnet; zero-shot + definition):

| Fine-tuned run | Accuracy % | Better than all three? |
|---|---|---|
| Gemma 25%, seed 0 / seed 1 | 81.81 / 83.25 | yes (p = 0.004 or smaller) |
| Gemma 25%, seed 2 | 79.31 | no difference (p = 0.28 to 0.71) |
| Gemma all data, seed 0 | 80.88 | vs Sonnet p = 0.005; vs GPT p = 0.10 and Gemma 4 p = 0.06 (not significant) |
| Gemma all data, seeds 1 / 2 | 82.69 / 83.88 | yes (p < 0.0002) |
| ConvNeXt-tiny all data, seeds 0-4 | 81.25 to 82.62 | yes, all five (p < 0.03) |
| ConvNeXt-tiny 25%, seeds 0-2 | 76.12 to 78.62 | no: significantly worse than GPT and Gemma 4 for seed 0 (p = 0.02, 0.04), not different for seeds 1 and 2 |

Against the model that was fine-tuned, the gain is large: Gemma 3 4B goes from 71.12% (same prompt, not tuned) and 69.00% (best prompt) to 81.5% (25% of the data) or 82.5% (all data); the 10-point gain over the untuned model is highly significant (260 vs 89 images, p = 1e-20).

## What the results show

1. **A 4-billion-parameter model fine-tuned on 454 labelled images matches or beats the best prompted frontier models**, by about 2.6 points of accuracy on average (81.5 vs 78.9), and with all 1,817 images by about 3.6 (82.5). The gap is real but modest and comparable in size to the seed-to-seed spread (sd 2.0 and 1.5): of the six Gemma runs, four are significantly better than all three best prompted results, the full-data seed 0 (80.88) is not significant against GPT and Gemma 4, and the 25% seed 2 (79.31) is not distinguishable from them.
2. **The macro-F1 gain is smaller than the accuracy gain.** Fine-tuned Gemma has macro-F1 72.8 (sd 3.6) at 25% data and 74.8 (sd 0.5) with all data, against 70.8 for the best prompted result (Sonnet), and Low recall (55% and 62%) is below Gemma 4's 5-shot result (69%). Fine-tuning lifted Low recall from 3% (untuned) to 55-62% and Medium from 55% to 67-70%, but Low stays the weakest class.
3. **The vision-only ConvNeXt control ties the fine-tuned language model.** At full data ConvNeXt-tiny (81.92, sd 0.58) and Gemma (all data 82.48, sd 1.51; 25% 81.46, sd 1.99) do not differ (Welch p = 0.60 and 0.73; 15 pairwise McNemar tests between the Gemma 25% and ConvNeXt seeds give p from 0.001 to 0.90 with Gemma ahead in 7 of 15). So for this task the language model brings no measurable accuracy advantage over a plain image classifier. With only 454 training images ConvNeXt falls to 77.2%, while Gemma stays at 81.5 (Welch p = 0.045, three seeds each, not corrected for multiple tests), so Gemma is the more data-efficient of the two.
4. **More data helps Gemma little, if at all:** 25% of the data 81.46 (sd 1.99), all data 82.48 (sd 1.51), Welch p = 0.52 with three seeds each; official val said the same (81.2 vs 81.6). The all-data runs are more balanced (macro-F1 sd 0.5 against 3.6) but this is a small effect on three seeds. ConvNeXt needs the full data to reach the same level (77.2 to 81.9, p = 0.015).
5. **Validation predicted the test result.** Official-val accuracy (never trained or selected on) was within 1 point of the test mean for both families (Gemma 25%: 81.2 vs 81.5; Gemma all: 81.6 vs 82.5; ConvNeXt: 82.1 vs 81.9). Holdout accuracy, which chose the epoch, was optimistic by 0.8 to 1.5 points (82.3 vs 81.5; 83.4 vs 81.9), as expected from selecting the best of several epochs on it.
6. **Prior correction (class offsets fitted on holdout) is not reliable.** It changed test accuracy by -7.7 to +2.7 points, helped Gemma at 25% on average (mean 82.50, sd 0.44; macro-F1 75.70) but hurt ConvNeXt at full data (79.46, sd 2.57; one seed lost 7.7 points). Raw predictions are the headline numbers; the corrected rows are in `*_test/results.md` in the run folders and `test_results_per_run.csv`.

## Errors

Most errors are between neighbouring classes (mean confusion matrices, rows = true class Low / Medium / High, columns = predicted):

| true class (rows) / predicted Low, Medium, High (columns) | Gemma 25%: L | M | H | Gemma all data: L | M | H | ConvNeXt all data: L | M | H |
|---|---|---|---|---|---|---|---|---|---|
| true Low | 122 | 91 | 9 | 137 | 82 | 3 | 131 | 78 | 13 |
| true Medium | 12 | 212 | 91 | 23 | 220 | 72 | 29 | 198 | 89 |
| true High | 1 | 93 | 970 | 1 | 100 | 963 | 2 | 79 | 982 |

About 35-40% of Low images are called Medium and about 30% of Medium images are called High. Neither model confuses Low with High often, and the two families make the same kind of mistakes.

## Follow-up: Gemma 4 12B (same split, prompt and once-only test rule)

The sections above are about Gemma 3 4B and ConvNeXt. Gemma 4 12B was fine-tuned afterwards; full tables, statistics and caveats are in [`Gemma4_12B_FineTune_Findings.md`](Gemma4_12B_FineTune_Findings.md).

| Model | Runs | Test accuracy % (mean, sd) | Macro-F1 % | Balanced acc. % | Recall Low / Medium / High % |
|---|---|---|---|---|---|
| Gemma 4 12B, not fine-tuned (same prompt) | 1 | 74.75 | 54.33 | 51.0 | 33 / 20 / 100 |
| Gemma 4 12B + LoRA, 25% of train data | 3 seeds | **83.19** (0.47) | 74.88 | 73.0 | 58 / 68 / 93 |
| Gemma 4 12B + LoRA, all train data | 3 seeds | **83.81** (0.39) | 76.40 | 75.1 | 63 / 70 / 92 |

Its lead over Gemma 3 4B (1.3 to 1.7 points) is not significant with three seeds each. Unlike Gemma 3, with all data it beats ConvNeXt-tiny (by 1.9 points, Welch p = 0.002).

## Caveats

- Three seeds (Gemma 25%, Gemma all data, ConvNeXt 25%) and five (ConvNeXt full) give only rough variances; the untuned model is a single run.
- The prompted results are single runs with closed or sampled models, whose own run-to-run variance has not been measured.
- The McNemar and Welch p-values are not corrected for the number of comparisons; read p between 0.01 and 0.05 as suggestive.
- The density label is a manual judgement, not a count threshold, so some of the remaining errors are label noise at class boundaries (see the audit in `README.md`).
- The test set is now spent for these configurations. Any further change of recipe (for example the Gemma 4 12B runs) should be tuned on holdout and official val only and then scored once with the same procedure.
