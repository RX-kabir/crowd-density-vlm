# gemma4-12b LoRA r16 subset25 seed0 epochs3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.0, 0.8, 0.0]

- selected_epoch: 3
- adapter: None
- train_images: 454
- lr: 0.0001
- effective_batch: 16
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 86.81 | 83.5 | 89.7 | 81.12 | 86.37 | 78.78 | 71.4 | 68.6 | 96.3 | 69.7 |
| holdout_val | prior-corrected | 455 | 87.25 | 84.0 | 90.1 | 82.62 | 87.25 | 81.55 | 73.8 | 78.0 | 92.9 | 65.1 |
| official_val | raw | 500 | 84.8 | 81.6 | 87.8 | 77.48 | 84.82 | 81.59 | 84.8 | 67.4 | 92.6 | 65.0 |
| official_val | prior-corrected | 500 | 82.0 | 78.6 | 85.4 | 75.4 | 82.38 | 80.4 | 84.8 | 68.8 | 87.6 | 61.2 |
