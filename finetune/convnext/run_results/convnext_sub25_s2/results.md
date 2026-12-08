# convnext convnext_tiny.fb_in22k_ft_in1k subset25 seed2

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.8, 0.1, 0.0]

- best_epoch: 9
- train_images: 454
- image_size: 384
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 79.34 | 75.8 | 82.9 | 65.49 | 78.25 | 63.38 | 40.5 | 55.1 | 94.6 | 70.8 |
| holdout_val | prior-corrected | 455 | 80.66 | 77.1 | 84.2 | 70.37 | 80.0 | 71.55 | 69.0 | 51.7 | 93.9 | 68.8 |
| official_val | raw | 500 | 79.2 | 75.4 | 82.8 | 66.13 | 78.81 | 67.98 | 57.6 | 53.5 | 92.9 | 68.2 |
| official_val | prior-corrected | 500 | 77.2 | 73.2 | 80.8 | 63.77 | 76.92 | 69.81 | 72.7 | 44.4 | 92.3 | 67.2 |
