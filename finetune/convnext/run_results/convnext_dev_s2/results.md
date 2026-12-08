# convnext convnext_tiny.fb_in22k_ft_in1k subset100 seed2

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.3, 0.0, 0.0]

- best_epoch: 6
- train_images: 1817
- image_size: 384
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.3 | 79.6 | 86.4 | 74.99 | 83.06 | 74.76 | 66.7 | 64.4 | 93.2 | 66.8 |
| holdout_val | prior-corrected | 455 | 81.76 | 78.0 | 85.1 | 72.65 | 81.27 | 77.9 | 90.5 | 50.0 | 93.2 | 66.6 |
| official_val | raw | 500 | 82.2 | 78.8 | 85.4 | 72.78 | 82.75 | 80.26 | 87.9 | 62.5 | 90.4 | 62.6 |
| official_val | prior-corrected | 500 | 76.0 | 72.2 | 79.4 | 62.96 | 76.94 | 75.03 | 93.9 | 41.7 | 89.5 | 61.8 |
