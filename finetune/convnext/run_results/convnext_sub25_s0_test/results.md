# convnext convnext_tiny.fb_in22k_ft_in1k weights convnext_sub25_s0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.9, 0.1, 0.0]

- best_epoch: loaded weights
- weights: runs/convnext_sub25_s0/best.pt
- train_images: none (weights scored)
- image_size: 384
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 79.12 | 75.4 | 82.6 | 67.14 | 79.35 | 67.34 | 47.6 | 65.3 | 89.2 | 63.1 |
| holdout_val | prior-corrected | 455 | 78.46 | 74.7 | 82.0 | 69.01 | 79.11 | 73.99 | 78.6 | 55.9 | 87.5 | 60.9 |
| official_val | raw | 500 | 74.4 | 70.4 | 78.0 | 62.46 | 75.22 | 66.01 | 57.6 | 56.2 | 84.2 | 60.8 |
| official_val | prior-corrected | 500 | 70.8 | 66.6 | 74.6 | 58.09 | 71.95 | 68.2 | 81.8 | 38.9 | 83.9 | 59.8 |
| test | raw | 1600 | 76.12 | 74.1 | 78.2 | 64.24 | 76.65 | 64.14 | 39.6 | 66.0 | 86.7 | 63.0 |
| test | prior-corrected | 1600 | 75.62 | 73.6 | 77.7 | 65.19 | 76.44 | 66.81 | 64.9 | 50.2 | 85.4 | 61.8 |
