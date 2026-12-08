# convnext convnext_tiny.fb_in22k_ft_in1k weights convnext_dev_s0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [3.0, 2.8, 0.0]

- best_epoch: loaded weights
- weights: runs/convnext_dev_s0/best.pt
- train_images: none (weights scored)
- image_size: 384
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.74 | 80.2 | 86.8 | 75.7 | 83.1 | 74.31 | 66.7 | 61.0 | 95.3 | 70.1 |
| holdout_val | prior-corrected | 455 | 77.36 | 73.4 | 81.3 | 72.76 | 78.57 | 76.64 | 73.8 | 78.8 | 77.3 | 52.5 |
| official_val | raw | 500 | 83.4 | 80.0 | 86.6 | 74.7 | 83.31 | 78.29 | 78.8 | 63.2 | 92.9 | 66.2 |
| official_val | prior-corrected | 500 | 75.4 | 71.4 | 79.2 | 68.02 | 77.13 | 76.73 | 81.8 | 72.2 | 76.2 | 51.0 |
| test | raw | 1600 | 82.62 | 80.7 | 84.4 | 72.95 | 82.29 | 70.82 | 56.3 | 61.9 | 94.3 | 69.4 |
| test | prior-corrected | 1600 | 74.94 | 72.8 | 77.1 | 69.03 | 76.88 | 72.43 | 60.4 | 80.6 | 76.3 | 52.6 |
