# gemma3-4b LoRA r16 subset100 seed0 epochs0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.0, 1.3, 0.0]

- selected_epoch: 0
- adapter: None
- train_images: 1817
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 70.77 | 66.4 | 74.7 | 44.11 | 67.08 | 46.21 | 0.0 | 49.2 | 89.5 | 73.0 |
| holdout_val | prior-corrected | 455 | 70.55 | 66.2 | 74.9 | 44.76 | 67.53 | 47.29 | 0.0 | 55.1 | 86.8 | 69.0 |
| official_val | raw | 500 | 76.2 | 72.4 | 80.0 | 51.06 | 73.85 | 51.77 | 3.0 | 62.5 | 89.8 | 69.2 |
| official_val | prior-corrected | 500 | 76.4 | 72.8 | 80.2 | 51.66 | 74.37 | 52.77 | 3.0 | 67.4 | 87.9 | 66.4 |
| test | raw | 1600 | 71.12 | 68.9 | 73.4 | 46.05 | 67.65 | 49.47 | 3.2 | 55.2 | 90.0 | 70.6 |
| test | prior-corrected | 1600 | 70.25 | 67.9 | 72.4 | 46.08 | 67.37 | 50.08 | 3.2 | 59.7 | 87.4 | 67.6 |
