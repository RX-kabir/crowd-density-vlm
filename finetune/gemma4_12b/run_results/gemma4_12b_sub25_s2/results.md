# gemma4-12b LoRA r16 subset25 seed2 epochs3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.4, -0.2, 0.0]

- selected_epoch: 3
- adapter: None
- train_images: 454
- lr: 0.0001
- effective_batch: 16
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 86.37 | 83.3 | 89.2 | 81.58 | 86.26 | 78.72 | 66.7 | 76.3 | 93.2 | 66.6 |
| holdout_val | prior-corrected | 455 | 87.03 | 84.0 | 89.9 | 83.16 | 86.92 | 80.93 | 73.8 | 75.4 | 93.6 | 66.8 |
| official_val | raw | 500 | 83.6 | 80.2 | 86.8 | 77.88 | 83.73 | 81.49 | 84.8 | 70.1 | 89.5 | 63.2 |
| official_val | prior-corrected | 500 | 83.2 | 79.6 | 86.4 | 76.72 | 83.24 | 81.42 | 87.9 | 66.0 | 90.4 | 64.2 |
