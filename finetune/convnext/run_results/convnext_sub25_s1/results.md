# convnext convnext_tiny.fb_in22k_ft_in1k subset25 seed1

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.3, 0.3, 0.0]

- best_epoch: 8
- train_images: 454
- image_size: 384
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 79.56 | 75.8 | 83.1 | 67.4 | 79.25 | 66.04 | 42.9 | 64.4 | 90.8 | 65.9 |
| holdout_val | prior-corrected | 455 | 80.44 | 76.9 | 84.0 | 71.2 | 80.59 | 73.64 | 71.4 | 59.3 | 90.2 | 64.0 |
| official_val | raw | 500 | 76.0 | 72.2 | 79.6 | 61.68 | 76.15 | 62.56 | 42.4 | 57.6 | 87.6 | 64.6 |
| official_val | prior-corrected | 500 | 74.2 | 70.0 | 77.8 | 61.66 | 75.16 | 68.25 | 69.7 | 49.3 | 85.8 | 61.6 |
