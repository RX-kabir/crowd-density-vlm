# convnext convnext_tiny.fb_in22k_ft_in1k subset100 seed1

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.2, -0.1, 0.0]

- best_epoch: 9
- train_images: 1817
- image_size: 384
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.08 | 79.6 | 86.4 | 75.13 | 82.89 | 75.84 | 71.4 | 63.6 | 92.5 | 66.4 |
| holdout_val | prior-corrected | 455 | 82.2 | 78.5 | 85.5 | 73.56 | 81.86 | 78.12 | 88.1 | 53.4 | 92.9 | 66.2 |
| official_val | raw | 500 | 79.2 | 75.4 | 82.8 | 68.38 | 79.88 | 75.09 | 78.8 | 57.6 | 88.9 | 62.0 |
| official_val | prior-corrected | 500 | 74.8 | 70.6 | 78.6 | 61.88 | 75.69 | 73.37 | 90.9 | 41.0 | 88.2 | 61.4 |
