# gemma4-12b LoRA r16 subset100 seed2 epochs3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.2, 0.8, 0.0]

- selected_epoch: 2
- adapter: None
- train_images: 1817
- lr: 0.0001
- effective_batch: 16
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 86.81 | 83.7 | 89.7 | 81.35 | 86.41 | 79.97 | 76.2 | 67.8 | 95.9 | 69.0 |
| holdout_val | prior-corrected | 455 | 87.91 | 85.1 | 90.8 | 83.03 | 87.88 | 82.91 | 78.6 | 76.3 | 93.9 | 65.3 |
| official_val | raw | 500 | 84.2 | 80.8 | 87.4 | 75.71 | 84.31 | 81.55 | 87.9 | 63.9 | 92.9 | 64.8 |
| official_val | prior-corrected | 500 | 82.2 | 78.8 | 85.6 | 73.53 | 82.47 | 80.13 | 87.9 | 61.8 | 90.7 | 63.4 |
