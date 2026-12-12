# Gemma 4 12B fine-tuned for crowd density: findings

Image in, one word out (Low / Medium / High). Same split, prompt, metrics and once-only test rule as the Gemma 3 4B runs ([`../README.md`](../README.md)). Every saved model was scored **once** on the 1,600 test images; all runs are reported. Reproduce with `python -I finetune/comparison/test_analysis_gemma4.py` (writes `test_results_per_run_gemma4.csv`).

**Check on the saved models.** Each adapter was reloaded before test scoring; all 48 holdout / official-val figures (accuracy and macro-F1, raw and prior-corrected, 6 runs) are identical to the training runs.

## Main result (1,600 test images, raw predictions)

| Model | Training images | Runs | Accuracy % (sd) | Macro-F1 % (sd) | Recall Low / Medium / High % |
|---|---|---|---|---|---|
| Gemma 4 12B, not fine-tuned (same prompt) | 0 | 1 | 74.75 | 54.33 | 33 / 20 / 100 |
| **Gemma 4 12B + LoRA** | 454 (25%) | 3 seeds | **83.19** (0.47) | 74.88 (1.07) | 58 / 68 / 93 |
| **Gemma 4 12B + LoRA** | 1,817 (all) | 3 seeds | **83.81** (0.39) | 76.40 (0.43) | 63 / 70 / 92 |
| Gemma 3 4B + LoRA | 454 (25%) | 3 seeds | 81.46 (1.99) | 72.79 (3.55) | 55 / 67 / 91 |
| Gemma 3 4B + LoRA | 1,817 (all) | 3 seeds | 82.48 (1.51) | 74.82 (0.51) | 62 / 70 / 91 |
| ConvNeXt-tiny (vision only) | 1,817 (all) | 5 seeds | 81.92 (0.58) | 72.89 (1.00) | 59 / 63 / 92 |
| Best image-only prompted accuracy (GPT-6.1 Terra, zero-shot + definition) | - | 1 | 78.88 | 61.73 | 27 / 54 / 97 |

Always answering High scores 66.44%.

## Per run

| Run | Epoch chosen | Accuracy % (95% bootstrap) | Macro-F1 % | Recall L / M / H % | Holdout / official-val accuracy % |
|---|---|---|---|---|---|
| untuned | 0 | 74.75 (72.8-76.8) | 54.33 | 33 / 20 / 100 | 73.0 / 76.8 |
| 25%, seed 0 | 3 | 83.25 (81.4-85.1) | 74.93 | 61 / 63 / 94 | 86.8 / 84.8 |
| 25%, seed 1 | 3 | 83.62 (81.8-85.5) | 75.93 | 60 / 70 / 93 | 84.4 / 83.6 |
| 25%, seed 2 | 3 | 82.69 (80.9-84.5) | 73.79 | 53 / 70 / 92 | 86.4 / 83.6 |
| all, seed 0 | 3 | 83.38 (81.6-85.2) | 76.32 | 64 / 71 / 91 | 87.7 / 81.8 |
| all, seed 1 | 2 | 84.12 (82.4-85.9) | 76.86 | 61 / 74 / 92 | 87.3 / 83.8 |
| all, seed 2 | 2 | 83.94 (82.1-85.7) | 76.02 | 65 / 64 / 94 | 86.8 / 84.2 |

## What the results show

1. **Fine-tuning helps Gemma 4 12B by 8 to 9 points.** 74.75% untuned, 83.19% with 25% of the data, 83.81% with all of it (every tuned run vs untuned: exact McNemar p < 1e-12). The gain is mostly on the weak classes: Low recall 33% to 58-63%, Medium recall 20% to 68-70%.
2. **It beats the prompted models.** Each of the six tuned runs is significantly better than each of the four strongest prompted results (GPT, Gemma 4 and Sonnet zero-shot + definition, Gemma 4 5-shot), all p < 1e-4. The margin over the best image-only prompted result (78.88%) is 4.3 to 4.9 points on the means, and macro-F1 is 74.9-76.4 against 70.75 for the best prompted macro-F1 (Sonnet).
3. **Against Gemma 3 4B the lead is small and not established.** Gemma 4 is ahead by 1.7 points at 25% data and 1.3 with all data, but with three seeds each the difference is not significant (Welch p = 0.27 and 0.26). Macro-F1 with all data differs by 1.6 points (p = 0.016), one of 12 uncorrected tests, so read it as suggestive. Between single runs, Gemma 4 is ahead in 7 of 9 seed pairs at 25% and 8 of 9 with all data; it is significantly better in 4 and 3 of those pairs, and Gemma 3 in none. Gemma 4 is also steadier across seeds (sd 0.4-0.5 against 1.5-2.0).
4. **Unlike Gemma 3, Gemma 4 with all data beats the vision-only control**, by a modest 1.9 points of accuracy (Welch p = 0.002) and 3.5 of macro-F1 (p = 0.001). It is ahead in all 15 seed pairs (9 significant by McNemar). With 25% of the data it is 6.0 points ahead of ConvNeXt trained on the same 25% (p = 0.008), and 1.3 ahead of ConvNeXt trained on all data (p = 0.019; only 3 of 15 pairs significant).
5. **More data helps little, if at all.** 83.19% to 83.81% (p = 0.15); macro-F1 74.88 to 76.40 (p = 0.12). Official validation even points the other way (84.0% with 25%, 83.3% with all). A quarter of the training images is enough to reach nearly the full result.
6. **Holdout accuracy was optimistic** by 2.7 points (25%) and 3.4 points (all data) against test, more than for Gemma 3 (0.8 to 1.5). Official validation, never used for any choice, was close to test for the tuned models (within about 0.8 points on the group means).
7. **Prior correction barely matters** for Gemma 4 (test accuracy changes of -0.56 to +0.56 points). The raw predictions are the headline numbers, as for the other models.

## Errors

Mean confusion matrices (rows = true class, columns = predicted):

| true \ predicted | Untuned: L | M | H | 25%: L | M | H | All data: L | M | H |
|---|---|---|---|---|---|---|---|---|---|
| Low (222) | 74 | 104 | 44 | 129 | 88 | 5 | 140 | 79 | 3 |
| Medium (315) | 4 | 63 | 248 | 14 | 214 | 87 | 18 | 219 | 77 |
| High (1,063) | 0 | 4 | 1,059 | 0 | 75 | 988 | 0 | 82 | 981 |

The untuned model calls most Medium images High. After tuning, almost all errors are between neighbouring classes; Low stays the weakest class, with about 35-40% of Low images called Medium.

## Recipe, and how it differs from Gemma 3

| | Gemma 3 4B | Gemma 4 12B |
|---|---|---|
| LoRA | rank 16, language model only | rank 16, language model only (65.6 M trainable) |
| Training | 3 epochs, lr 1e-4, effective batch 16 | same |
| Micro-batch x accumulation | 2 x 8 | 4 x 4 |
| Image input | 896 x 896 | 768 x 768 (about 256 soft tokens) |
| Precision | bf16 | bf16, thinking off |
| Hardware | RTX 3090 (lab PC) | A40 48 GB (RunPod) |

The image size differs because each model has its own input format, so the comparison is between two complete recipes, not between model weights alone.

## Cost

A 25% run took about 24 minutes to train and 11 to score on the test set; an all-data run about 64 minutes and 8 to 11. All seven test scorings and six training runs cost about $3.7 of RunPod time (A40 at about $0.60/h), plus about $0.18 for the smoke test.

## Caveats

- Three seeds per configuration give only rough variances; the untuned model is a single run. Seeds change training order, LoRA dropout and initialisation, not the data split.
- The all-data runs were added after the first 25% test result had been seen, to mirror the Gemma 3 set. The recipe was not changed and all seeds are reported.
- The p-values are not corrected for the number of comparisons; read values between 0.01 and 0.05 as suggestive.
- The prompted results are single runs of sampled or closed models, served differently (for Gemma 4: vLLM, images up to 512 px, 280 image tokens), with their own prompts.
- The untuned figure uses the short one-word prompt of the fine-tuning task. With the density definition the untuned model scored 78.56% in the prompted benchmark, so part of the gain from 74.75% can also be had from a better prompt.
- The density label is a manual judgement, not a count threshold, so some errors are label noise at class boundaries.
- The test set is now spent for these configurations; a changed recipe should be tuned on holdout and official val only.
