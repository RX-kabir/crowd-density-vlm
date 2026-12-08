# convnext convnext_tiny.fb_in22k_ft_in1k weights convnext_dev_s3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [2.8, 0.9, 0.0]

- best_epoch: loaded weights
- weights: runs/convnext_dev_s3/best.pt
- train_images: none (weights scored)
- image_size: 384
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.74 | 80.2 | 87.0 | 75.15 | 83.13 | 73.8 | 64.3 | 61.9 | 95.3 | 69.9 |
| holdout_val | prior-corrected | 455 | 78.68 | 74.7 | 82.2 | 69.24 | 79.12 | 78.02 | 97.6 | 48.3 | 88.1 | 61.3 |
| official_val | raw | 500 | 84.6 | 81.4 | 87.8 | 75.54 | 84.68 | 80.85 | 84.8 | 63.9 | 93.8 | 66.0 |
| official_val | prior-corrected | 500 | 71.8 | 67.6 | 75.6 | 58.21 | 73.78 | 71.05 | 90.9 | 36.8 | 85.4 | 58.8 |
| test | raw | 1600 | 82.31 | 80.4 | 84.2 | 72.92 | 81.99 | 70.8 | 57.7 | 61.0 | 93.8 | 69.5 |
| test | prior-corrected | 1600 | 79.88 | 77.9 | 81.8 | 69.49 | 80.04 | 72.48 | 81.1 | 47.0 | 89.4 | 63.3 |
