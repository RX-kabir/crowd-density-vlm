# Gemma 3 4B fine-tuned for crowd density (LoRA) and a ConvNeXt control

**Status:** 14 runs finished (4 Gemma 3 4B, 10 ConvNeXt). The tables below are **holdout and official-val numbers only; the test-set results (15 runs, each scored once) are in [`Test_Results.md`](Test_Results.md)**: Gemma LoRA 25% 81.5% (sd 2.0), Gemma LoRA all data 82.5% (sd 1.5), ConvNeXt-tiny 81.9% (sd 0.6), untuned Gemma 71.1%, best prompted model 78.9%. Two further full-data Gemma seeds (1, 2; holdout 83.5 / 84.6, official val 81.8 / 84.6) were trained after the tables below were written and are not in them; with seed 0 the full-data official-val mean is 81.6 (sd 3.1). Per-run files are in `../gemma3_4b/run_results/` and `../convnext/run_results/` (results table, per-image predictions, training history, log); `compare_runs.py` (this folder) reproduces every comparison below from those files.

**Setup, Gemma runs.** Task: image in, one word out (Low / Medium / High), no counts, no YOLO. LoRA rank 16 on the language model only (29.8 M trainable parameters; vision tower and projector frozen), bf16, images squashed to 896x896, prompt "Classify the crowd density in this image as Low, Medium or High. Answer with one word.", learning rate 1e-4, 3 epochs, effective batch 16. The model is scored on the next-token scores of the three label words (no generation, no unparseable answers). The epoch is selected on `holdout_val` (455 images from the official train set, stratified) by macro-F1; in all three 25% runs this was the last epoch. `official_val` (500 images) was never trained or selected on. Prior correction offsets are fitted on `holdout_val`. The seed changes the training order, the LoRA dropout and the LoRA starting values; the split is fixed, so all runs see the same images.

**Setup, ConvNeXt control.** Vision only, no text: timm `convnext_{tiny,small,base}.fb_in22k_ft_in1k` at 384 px, AdamW lr 1e-4, weight decay 0.05, one-cycle schedule, 12 epochs, batch 32, label smoothing 0.1, random crop / flip / colour jitter. Epoch selected on `holdout_val` macro-F1 (any of 12, so this model selection is a lot freer than for Gemma). "All" = all 1,817 training images, "25%" = the same 454 images the Gemma 25% runs use.

## 1. Results (raw predictions, no prior correction)

Mean (standard deviation) over seeds where there are several:

| Configuration | Runs | Training images | Holdout acc. % | Holdout macro-F1 | Official-val acc. % | Official-val macro-F1 | Official-val balanced acc. % | Official-val recall L / M / H % |
|---|---|---|---|---|---|---|---|---|
| Untuned Gemma 3 4B, same prompt | 1 | 0 | 70.77 | 44.1 | not measured | - | - | holdout: 0 / 49 / 89 |
| Gemma LoRA, 25% | 3 | 454 | 82.27 (0.92) | 75.3 (2.4) | **81.20 (0.87)** | 74.0 (1.7) | 80.1 (0.9) | 89 / 63 / 89 |
| Gemma LoRA, all | 1 | 1,817 | 83.08 | 79.1 | 78.4 | 70.7 | 79.3 | 91 / 63 / 84 |
| ConvNeXt-tiny, 25% | 3 | 454 | 79.34 (0.22) | 66.7 (1.0) | 76.53 (2.44) | 63.4 (2.4) | 65.5 (2.7) | 53 / 56 / 88 |
| ConvNeXt-tiny, all | 5 | 1,817 | 83.38 (0.33) | 75.1 (0.5) | **82.12 (2.07)** | 72.7 (2.8) | 78.5 (2.3) | 84 / 60 / 92 |
| ConvNeXt-small, all | 1 | 1,817 | 81.98 | 73.6 | 79.8 | 69.8 | 74.4 | 73 / 62 / 89 |
| ConvNeXt-base, all | 1 | 1,817 | 82.64 | 71.0 | 82.8 | 73.3 | 76.4 | 73 / 65 / 92 |
| Always answer High | - | - | 64.8 | - | 64.6 | - | 33.3 | 0 / 0 / 100 |

Individual runs, official val accuracy (95% CI about +/- 3.3): Gemma 25% 80.6 / 80.8 / 82.2; Gemma all 78.4; ConvNeXt-tiny all 83.4 / 79.2 / 82.2 / 84.6 / 81.2; ConvNeXt-tiny 25% 74.4 / 76.0 / 79.2; small 79.8; base 82.8. All fine-tuned runs are far above always-High (exact binomial p < 1e-10). The untuned model with the same prompt predicts High for 73% of the holdout images and never predicts Low. For orientation only (different image sets): the best prompted Gemma 3 4B result on the 1,600 test images was 69.0%, the best prompted Gemma 4 12B 78.56%.

Run times (RTX 3090): Gemma 25% about 75-77 minutes each, Gemma all 3 h 10 min; ConvNeXt-tiny 2 min, tiny 25% 40 s, small 4 min, base 6 min.

## 2. What the numbers mean

- **Fine-tuning gives about +11 to +12 points over the untuned Gemma** on holdout (70.8 to 82-83), and the model starts predicting all three classes.
- **Run-to-run spread is 1-5 points, larger than most differences we are trying to judge.** Gemma 25%: sd 0.9 (80.6-82.2 on official val). ConvNeXt-tiny, same data, same settings, only the seed changed: official val 79.2 to 84.6 (sd 2.1); seed 1 against seed 3 differ by 5.4 points (McNemar p < 0.001). The holdout figure of ConvNeXt barely moves (sd 0.33) because the epoch is chosen on that same set; it hides the real variation and is optimistic. **Official val is the only unbiased column.** The first ConvNeXt run (83.4%) was an upper-middle draw, not a typical one.
- **At full data, ConvNeXt-tiny and Gemma 25% are tied.** Official val 82.1 against 81.2 (Welch test over runs p = 0.42; holdout 83.4 against 82.3, p = 0.16). The earlier statement that ConvNeXt beats the full-data Gemma run does not hold across seeds: it did for ConvNeXt seed 0 (McNemar p = 0.010) but not for seed 1 (p = 0.74) or seed 4 (p = 0.14). The full Gemma run (78.4) is a single seed and the lowest of all Gemma runs, but its distance from the others is within what ConvNeXt's own seed spread produces.
- **With little data, Gemma is clearly better.** On the same 454 images Gemma gives 81.2 (official val) against 76.5 for ConvNeXt-tiny, and 82.3 against 79.3 on holdout (Welch over runs: p = 0.067 on official val, p = 0.026 on holdout; single-seed pairs on official val: p = 0.004, 0.029 and 0.14). ConvNeXt gains 5.6 points from 4x the data (p = 0.033; holdout +4.0, p < 0.001), Gemma gains nothing. The 25% ConvNeXt models mostly fail on Low (recall 53% against 89% for Gemma) and on small crowds (65% accuracy up to 20 people). So the language-model prior seems to matter when data is scarce; with 1,817 images the vision model catches up.
- **Larger ConvNeXt backbones do not help.** Small 79.8 and base 82.8 (one seed each) lie inside the tiny seed range (79.2-84.6). Small is below tiny seed 0 in a paired test (p = 0.013), but that seed was an upper draw.
- **More Gemma training data did not help; it was, if anything, worse.** The full run (78.4% on official val) is below all three 25% seeds (full vs seed 2: McNemar p = 0.016; vs seeds 1 and 0: p = 0.13, 0.16); on holdout all are equal. One seed, tests uncorrected for multiple comparisons: the safe statement is "no sign that 4x the data helps".
- **Combining a ConvNeXt and a Gemma gives a clear gain.** Averaging the log-probabilities of the five ConvNeXt-tiny runs and the three Gemma 25% runs (family-balanced weights are no different: 86.0) gives **85.8% on official val and 85.1% on holdout**, against 83.0 / 83.1 for the five ConvNeXt alone and 81.4 / 83.5 for the three Gemma alone (official-val McNemar p = 0.029 and 0.002; holdout p = 0.15 and 0.40, same direction). It is not a size effect: any single ConvNeXt plus any single Gemma (15 pairs) gives 84.9 on both sets (range 83.2-86.6 on official val), above either single model (82.1 and 81.2), while three ConvNeXt together give only 83.0. The two kinds of model make different mistakes: they give the same answer on 82-85% of images, and only about 10% are wrong in both. Nothing was tuned on this: weights are equal, the members are all runs we have. It is an exploratory result on 955 images. The project does not combine models (decision), so it is reported as an observation and not used as the final system.
- **Seeds of the same model make correlated errors.** Averaging the three Gemma seeds gives 81.4% on official val (single seeds 80.6-82.2), five ConvNeXt seeds 83.0 (single 79.2-84.6): ensembling seeds mostly smooths the lucky and unlucky draws; the gain comes from mixing the two families.
- **Prior correction did not help.** Fitted on holdout it changes holdout accuracy for the Gemma 25% runs by -0.4, +1.5 and +0.7 (and lowers it for ConvNeXt), and it lowers official-val accuracy in all 14 runs, by 1.4 to 12.8 points (Gemma 25%: 80.6 to 78.6, 80.8 to 78.0, 82.2 to 78.4; ConvNeXt-tiny seed 3: 84.6 to 71.8). The offsets are fitted on only 42 Low images and do not carry over. The raw results are the main ones; prior correction stays an ablation.
- **Training is deterministic for a given seed** (the interrupted first pilot reproduced the same epoch-2 numbers), so seeds are the only source of variation measured here.

## 3. Where the errors are

Confusion matrices on official val (rows = true Low / Medium / High, columns = predicted):

| Run | Low | Medium | High |
|---|---|---|---|
| Gemma 25%, seed 0 | 31 / 1 / 1 | 30 / 84 / 30 | 1 / 34 / 288 |
| Gemma 25%, seed 2 | 26 / 6 / 1 | 17 / 102 / 25 | 0 / 40 / 283 |
| Gemma all | 30 / 2 / 1 | 35 / 91 / 18 | 1 / 51 / 271 |
| ConvNeXt-tiny, seed 0 | 26 / 7 / 0 | 22 / 91 / 31 | 1 / 22 / 300 |
| ConvNeXt-tiny 25%, seed 0 | 19 / 13 / 1 | 32 / 81 / 31 | 2 / 49 / 272 |
| ConvNeXt-base | 24 / 8 / 1 | 22 / 93 / 29 | 2 / 24 / 297 |

- Almost all errors are between **neighbouring classes**; a jump between Low and High is rare (0-3 images per set).
- **Medium is the weak class** in every run (official-val recall 54-71%). Medium images are called Low (17-35 of 144) or High (18-31). Gemma loses more on High called Medium (34-51 of 323) than the full-data ConvNeXt models (22-24; the 25% ConvNeXt makes 49), which in turn call more Medium images High.
- On official val the models over-predict Low more than on the holdout set (35 of 144 Medium called Low for the full Gemma run against 12 of 118 in the holdout set), so the holdout set does not represent official val equally well.
- **Accuracy by true count** (holdout + official val pooled, n = 955; bands 0-20, 21-50, 51-100, 101-200, 201-500, 501-1,000, above 1,000; mean over runs of a configuration): Gemma 25% 72 / 75 / 77 / 82 / 88 / 97 / 97; ConvNeXt-tiny all 73 / 75 / 78 / 86 / 88 / 94 / 96; ConvNeXt-tiny 25% 65 / 73 / 72 / 79 / 84 / 90 / 96. Small and medium crowds are the hard cases for every model, as for all prompted models: in small scenes the class follows the look of the scene, not the count.
- From the first full Gemma run: scene types with n >= 25, worst street (64.5%) and gathering (66.7%), best rally (96%) and protest (91%). Predictions with probability above 0.9 are 90-96% correct (59-67% of the images), below 0.6 only 35-59% correct, so a "reject if unsure" rule would work for Gemma. Not checked for the other runs.

## 4. Practical notes

- Gemma on a 24 GB card: `--micro-bs 2 --accum 8 --eval-bs 2` (the default evaluation batch of 8 runs out of memory in the SigLIP attention). Another job (vLLM) sometimes occupies the second GPU. ConvNeXt-base at batch 32 fits on a 3090.
- The best Gemma adapters (`best_adapter`) and the best ConvNeXt weights (`best.pt`) are on the lab PC; they are not copied into the repository.
- Further Gemma ablations should use the 25% subset (1.3 h against 3.2 h, no accuracy difference). ConvNeXt experiments take minutes.

## 5. Open questions and next steps

1. **Test evaluation: done** (no mixing of models; see [`Test_Results.md`](Test_Results.md)). The saved models were reloaded (`--adapter` / `--weights`; holdout and official-val numbers reproduced exactly for all 12 runs) and each scored once on the 1,600 test images: Gemma LoRA 25% seeds 0-2, Gemma LoRA all seeds 0-2, untuned Gemma, ConvNeXt-tiny all seeds 0-4, ConvNeXt-tiny 25% seeds 0-2. Result: Gemma 25% 81.46 (sd 1.99), Gemma all 82.48 (sd 1.51), ConvNeXt all 81.92 (sd 0.58), all tied (Welch p = 0.52 to 0.73); each is about 2.6 to 3.6 points above the best prompted model, significant for four of six Gemma runs and all five ConvNeXt full-data runs. Seeds 1 and 2 of the full-data Gemma were added afterwards; all three are reported.
2. **Vision-side LoRA for Gemma** (needs a code change): lower priority now that the vision model alone already matches Gemma at full data.
3. **Gemma 4 12B** with the same recipe (RunPod, check library support first): the question is whether a larger model beats fine-tuned Gemma 3 4B and the ConvNeXt control, and whether its data efficiency (the 25% result) carries over.
4. A longer schedule for Gemma (epoch 3 was best in all three 25% runs), if time allows.

## 6. Caveats

Holdout and official val only (455 and 500 images; 42 and 33 Low images); official-val 95% intervals are about +/- 3.3 points. Three seeds for Gemma 25%, five for ConvNeXt-tiny, three for ConvNeXt-tiny 25%, one each for Gemma all, small and base. The holdout set is optimistic for every model that picked its epoch on it. Tests are uncorrected for the number of comparisons, and the ensemble comparison is exploratory (it was looked at after the individual results). One hyper-parameter setting per model (not tuned); the test-set results (`Test_Results.md`) agree with official val to within about 1 point.
