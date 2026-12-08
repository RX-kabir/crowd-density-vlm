# convnext convnext_small.fb_in22k_ft_in1k subset100 seed0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.9, 0.1, 0.0]

- best_epoch: 8
- train_images: 1817
- image_size: 384
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 81.98 | 78.5 | 85.3 | 73.55 | 81.97 | 73.23 | 61.9 | 66.9 | 90.8 | 64.8 |
| holdout_val | prior-corrected | 455 | 80.0 | 75.8 | 83.5 | 70.63 | 80.26 | 77.33 | 90.5 | 51.7 | 89.8 | 62.6 |
| official_val | raw | 500 | 79.8 | 76.2 | 83.2 | 69.82 | 80.22 | 74.36 | 72.7 | 61.8 | 88.5 | 62.8 |
| official_val | prior-corrected | 500 | 72.6 | 68.6 | 76.6 | 59.36 | 73.8 | 72.37 | 93.9 | 36.8 | 86.4 | 60.2 |
