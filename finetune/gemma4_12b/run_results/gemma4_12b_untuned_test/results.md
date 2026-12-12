# gemma4-12b LoRA r16 subset100 seed0 epochs0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [2.8, -2.4, 0.0]

- selected_epoch: 0
- adapter: None
- train_images: 1817
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 72.97 | 68.8 | 76.9 | 55.17 | 67.29 | 51.62 | 35.7 | 19.5 | 99.7 | 87.5 |
| holdout_val | prior-corrected | 455 | 72.53 | 68.1 | 76.5 | 56.37 | 65.35 | 55.15 | 54.8 | 11.0 | 99.7 | 89.2 |
| official_val | raw | 500 | 76.8 | 73.2 | 80.4 | 66.06 | 72.35 | 65.49 | 69.7 | 27.1 | 99.7 | 84.2 |
| official_val | prior-corrected | 500 | 75.0 | 71.6 | 78.6 | 61.48 | 68.99 | 65.74 | 78.8 | 18.8 | 99.7 | 84.8 |
| test | raw | 1600 | 74.75 | 72.8 | 76.8 | 54.33 | 70.24 | 50.99 | 33.3 | 20.0 | 99.6 | 84.4 |
| test | prior-corrected | 1600 | 74.88 | 72.9 | 76.9 | 54.66 | 69.38 | 52.17 | 45.5 | 11.1 | 99.9 | 86.4 |
