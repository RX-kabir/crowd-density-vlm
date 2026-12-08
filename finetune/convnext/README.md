# ConvNeXt control (vision only)

The same task, split and metrics as the Gemma runs, but with a plain image classifier (no language model), to show how much of the result comes from the image features alone. Task, data roles and protocol: [`../README.md`](../README.md).

| | |
|---|---|
| `04_train_convnext.py` | timm `convnext_{tiny,small,base}.fb_in22k_ft_in1k` at 384 px, AdamW lr 1e-4, one-cycle schedule, 12 epochs, label smoothing 0.1, crop / flip / colour jitter. `--weights` scores saved weights without retraining (same `--model` and `--size` as the training run); the test set is only used with `--final`, once per run folder |
| `run_results/` | one folder per run (no weights). `convnext_dev_s0-4`: ConvNeXt-tiny, all training images, five seeds; `convnext_sub25_s0-2`: tiny, 25% of the images; `convnext_small_s0`, `convnext_base_s0`: larger backbones (validation only). `*_test`: saved weights scored once on the 1,600 test images (tiny only) |

Test result (ConvNeXt-tiny, all data, five seeds): **81.9%** (sd 0.6); with 25% of the data 77.2% (sd 1.3). It ties fine-tuned Gemma 3 4B at full data and is clearly worse with only 454 training images; see [`../comparison/Test_Results.md`](../comparison/Test_Results.md). The weights (`best.pt`) are on the lab PC at `~/crowd/finetune/runs/<run>/best.pt`.
