# convnext convnext_tiny.fb_in22k_ft_in1k subset100 seed4

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.5, 0.5, 0.0]

- best_epoch: 4
- train_images: 1817
- image_size: 384
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.08 | 79.3 | 86.4 | 74.32 | 82.41 | 73.98 | 69.0 | 57.6 | 95.3 | 69.7 |
| holdout_val | prior-corrected | 455 | 81.76 | 78.0 | 85.1 | 72.97 | 81.6 | 76.87 | 83.3 | 55.1 | 92.2 | 65.3 |
| official_val | raw | 500 | 81.2 | 77.6 | 84.6 | 71.95 | 80.77 | 78.08 | 87.9 | 53.5 | 92.9 | 67.8 |
| official_val | prior-corrected | 500 | 75.4 | 71.6 | 79.0 | 61.38 | 75.58 | 72.91 | 90.9 | 36.8 | 91.0 | 64.4 |
