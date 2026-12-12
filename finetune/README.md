# Fine-tuning for crowd density (Phase 1: data and protocol)

**Task.** One image in, one density label out: Low (0), Medium (1) or High (2). No counting, no YOLO count, no reasoning text. Only `crowd_density` is a training target; `total_count`, `scene_type` and the `confusion` column of `train.csv` are never used for training.

**Models.** Gemma 3 4B (lab PC, RTX 3090) and Gemma 4 12B (RunPod A40), plus a vision-only ConvNeXt control. All three phases are done: Phase 1 (this folder's split, metrics and baselines); Phase 2, Gemma 3 4B and ConvNeXt, tuned on holdout and official val and then each scored once on the test set (15 runs, [`comparison/Test_Results.md`](comparison/Test_Results.md), validation results in [`comparison/Gemma3_4B_FineTune_Findings.md`](comparison/Gemma3_4B_FineTune_Findings.md)); Phase 3, Gemma 4 12B with the same protocol (7 test scorings: untuned, 25% and all data with three seeds each, [`comparison/Gemma4_12B_FineTune_Findings.md`](comparison/Gemma4_12B_FineTune_Findings.md)).

## Data roles (`splits/manifest.csv`, seed 42)

| Role | Images | Low / Medium / High | Used for |
|---|---|---|---|
| `fit` | 1,817 | 166 / 472 / 1,179 | training (80% of the official train set, stratified by density) |
| `holdout_val` | 455 | 42 / 118 / 295 | choosing the epoch, hyper-parameters and the prior correction |
| `official_val` | 500 | 33 / 144 / 323 | second check, never trained on |
| `test` | 1,600 | 222 / 315 / 1,063 | **used once, at the end**; the same images as every earlier result |

`in_50` and `in_25` flag nested, stratified subsets of `fit` (908 and 454 images) for the learning curve. The images themselves are not in the repository (`JHU-CROWD++/` is git-ignored; paths in the manifest are relative to it).

## Folder layout

```
finetune/
  README.md                this file: task, data roles, protocol, shared code
  01_audit_data.py  02_make_split.py  03_prompted_baselines.py  metrics.py  test_metrics.py  common.py   shared by every model
  splits/                  the fixed split (manifest.csv), audit report, prompted baselines
  gemma3_4b/               Gemma 3 4B LoRA: 05_train_gemma3_lora.py, README, run_results/ (13 run folders)
  convnext/                vision-only control: 04_train_convnext.py, README, run_results/ (18 run folders)
  gemma4_12b/              Gemma 4 12B LoRA: 06_train_gemma4_lora.py, README, RUNPOD.md, run_results/ (13 run folders + logs)
  comparison/              models side by side: findings, test results, compare_runs.py, test_analysis.py, test_analysis_gemma4.py
  lab_pc.sh  LAB_PC.md  lab_pc_package/    helper and instructions for the Linux lab PC
```

## Files

| File | What it does |
|---|---|
| `01_audit_data.py` | checks the local dataset: every CSV row has an image, labels valid, counts agree with `image_labels.txt`, test labels equal `data/test_labels.csv`, no exact duplicate or shared image between splits. Output: `splits/audit_report.txt` |
| `02_make_split.py` | builds `splits/manifest.csv` and `splits/split_summary.csv` (deterministic) |
| `metrics.py` | the one evaluation used for every run: accuracy, weighted and macro F1, per-class recall, bootstrap interval, exact McNemar, binomial test against always-High, prior correction fitted on validation only |
| `test_metrics.py` | recomputes five published Gemma 4 results with `metrics.py` (all five match to 0.01) |
| `03_prompted_baselines.py` | the image-only prompted results to beat: `splits/prompted_baselines.csv` |
| `common.py` | helpers shared by the training scripts (manifest loading, which images a run may use, the test-set guard, reporting) |
| `gemma3_4b/05_train_gemma3_lora.py` | Gemma 3 4B LoRA training and scoring (test set only with `--final`; `--adapter` scores a saved adapter without retraining) |
| `convnext/04_train_convnext.py` | the ConvNeXt control (same options; `--weights` scores saved weights) |
| `comparison/compare_runs.py` | read-only comparison of all runs on holdout and official val (seed spread, McNemar, ensemble, confusion, accuracy by count) |
| `comparison/test_analysis.py` | read-only analysis of the `*_test` run folders: test metrics per run and per group, McNemar against the prompted models, confusion matrices; writes `comparison/test_results_per_run.csv` |
| `gemma4_12b/06_train_gemma4_lora.py` | the same for Gemma 4 12B (`--epochs 0` scores the untuned model) |
| `comparison/test_analysis_gemma4.py` | read-only test analysis of Gemma 4 against Gemma 3, ConvNeXt and the prompted models; writes `comparison/test_results_per_run_gemma4.csv` |
| `lab_pc.sh`, `LAB_PC.md` | run the scripts on the lab PC (they use the layout above) |

Run from the repository root, for example `python -I finetune/comparison/test_analysis.py`.

## Audit result

0 problems: 2,272 / 500 / 1,600 images, all readable, no duplicates inside or between splits. The 1,600 test labels are identical to the file used for all earlier models. All 2,207 distinct 5-shot support images are train images, none is a test image. Image sizes vary widely (width 169 to 10,088 px, median about 1,000), so the resolution given to the model is a design decision for Phase 2. The density label is a manual judgement, not a count threshold: Low images range from 0 to 2,842 people, Medium from 4 to 8,091 and High from 4 to 25,791, so some boundary noise is unavoidable.

## Protocol (fixed before any training)

1. Train on `fit` only. Select the epoch, learning rate and prior correction on `holdout_val` only. `official_val` is a second check. The test set is evaluated once per final configuration.
2. One fixed prompt, identical in training and evaluation, for example "Classify the crowd density in this image as Low, Medium or High. Answer with one word." Target: that one word.
3. Report on all 1,600 test images: accuracy with a bootstrap interval, macro-F1, recall of each class (Medium is the weak class), balanced accuracy, and McNemar against the prompted baselines. Accuracy alone is not enough: answering High for every image scores 66.44%.
4. Prior correction (class offsets on the log-probabilities) is fitted on `holdout_val`, never on the test set. Report results with and without it.
5. Planned ablations: training-set size (25 / 50 / 100% of `fit`), LoRA rank, and 2-3 seeds on the 4B model for run-to-run variance.
6. Same training recipe on both models: LoRA in bf16, same data, prompt, epochs and image resolution.

## Prompted results to beat (Experiment A, image only, 1,600 test images)

| Model | Prompt | Accuracy % (95% CI) | Macro-F1 % | Recall Low / Medium / High % |
|---|---|---|---|---|
| Gemma 3 4B | 5-shot | 69.00 (66.6-71.3) | 47.5 | 7 / 60 / 85 |
| Gemma 3 4B | zero-shot | 64.69 (62.4-67.1) | 42.5 | 2 / 63 / 78 |
| Gemma 3 4B | zero-shot + definition | 42.50 (40.1-44.8) | 31.0 | 1 / 91 / 37 |
| Gemma 4 12B | 5-shot | 76.50 (74.3-78.5) | 70.1 | 69 / 63 / 82 |
| Gemma 4 12B | zero-shot | 73.50 (71.3-75.6) | 52.0 | 28 / 21 / 99 |
| Gemma 4 12B | zero-shot + definition | **78.56** (76.6-80.6) | 64.7 | 41 / 44 / 96 |
| always answer High | - | 66.44 | 26.6 | 0 / 0 / 100 |

Two of the three Gemma 3 4B prompts are at or below the always-High line, so for that model the interesting question is how far fine-tuning moves it off the floor. For Gemma 4 the best prompted result is 78.56% accuracy, and the weak spot is Low and Medium recall (41% and 44%).

## Settled points and what is left

- Image size: 896 x 896 for Gemma 3 4B and 768 x 768 for Gemma 4 12B (each model's own input format).
- Gemma 4 image training works with transformers 5.26.0 and peft 0.22.0.
- The ConvNeXt control is reported on the same split.
- Not done: the planned ablations of LoRA rank and the 50% training subset.
