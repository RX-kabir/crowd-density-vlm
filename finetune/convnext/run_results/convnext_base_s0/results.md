# convnext convnext_base.fb_in22k_ft_in1k subset100 seed0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.0, 0.0, 0.0]

- best_epoch: 11
- train_images: 1817
- image_size: 384
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 82.64 | 79.1 | 85.7 | 70.98 | 81.59 | 68.13 | 47.6 | 60.2 | 96.6 | 71.9 |
| holdout_val | prior-corrected | 455 | 82.42 | 78.9 | 85.7 | 72.17 | 81.41 | 73.47 | 73.8 | 50.0 | 96.6 | 70.8 |
| official_val | raw | 500 | 82.8 | 79.4 | 86.0 | 73.26 | 82.86 | 76.42 | 72.7 | 64.6 | 92.0 | 65.4 |
| official_val | prior-corrected | 500 | 79.0 | 75.4 | 82.6 | 66.77 | 79.26 | 75.14 | 84.8 | 48.6 | 92.0 | 65.2 |
