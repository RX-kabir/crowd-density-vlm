# convnext convnext_tiny.fb_in22k_ft_in1k weights convnext_dev_s1

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.2, -0.1, 0.0]

- best_epoch: loaded weights
- weights: runs/convnext_dev_s1/best.pt
- train_images: none (weights scored)
- image_size: 384
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.08 | 79.6 | 86.4 | 75.13 | 82.89 | 75.84 | 71.4 | 63.6 | 92.5 | 66.4 |
| holdout_val | prior-corrected | 455 | 82.2 | 78.5 | 85.5 | 73.56 | 81.86 | 78.12 | 88.1 | 53.4 | 92.9 | 66.2 |
| official_val | raw | 500 | 79.2 | 75.4 | 82.8 | 68.38 | 79.88 | 75.09 | 78.8 | 57.6 | 88.9 | 62.0 |
| official_val | prior-corrected | 500 | 74.8 | 70.6 | 78.6 | 61.88 | 75.69 | 73.37 | 90.9 | 41.0 | 88.2 | 61.4 |
| test | raw | 1600 | 81.44 | 79.6 | 83.4 | 73.18 | 81.87 | 72.58 | 59.0 | 68.9 | 89.8 | 64.6 |
| test | prior-corrected | 1600 | 80.75 | 78.8 | 82.6 | 71.82 | 80.97 | 73.12 | 74.8 | 54.9 | 89.7 | 64.4 |
