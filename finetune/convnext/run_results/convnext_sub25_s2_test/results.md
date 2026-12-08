# convnext convnext_tiny.fb_in22k_ft_in1k weights convnext_sub25_s2

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.8, 0.1, 0.0]

- best_epoch: loaded weights
- weights: runs/convnext_sub25_s2/best.pt
- train_images: none (weights scored)
- image_size: 384
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 79.34 | 75.8 | 82.9 | 65.49 | 78.25 | 63.38 | 40.5 | 55.1 | 94.6 | 70.8 |
| holdout_val | prior-corrected | 455 | 80.66 | 77.1 | 84.2 | 70.37 | 80.0 | 71.55 | 69.0 | 51.7 | 93.9 | 68.8 |
| official_val | raw | 500 | 79.2 | 75.4 | 82.8 | 66.13 | 78.81 | 67.98 | 57.6 | 53.5 | 92.9 | 68.2 |
| official_val | prior-corrected | 500 | 77.2 | 73.2 | 80.8 | 63.77 | 76.92 | 69.81 | 72.7 | 44.4 | 92.3 | 67.2 |
| test | raw | 1600 | 78.62 | 76.5 | 80.7 | 66.33 | 78.0 | 63.96 | 41.0 | 58.4 | 92.5 | 70.2 |
| test | prior-corrected | 1600 | 79.38 | 77.4 | 81.4 | 68.98 | 79.01 | 67.32 | 57.7 | 52.4 | 91.9 | 69.4 |
