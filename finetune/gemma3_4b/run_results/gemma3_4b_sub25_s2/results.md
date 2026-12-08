# gemma3-4b LoRA r16 subset25 seed2 epochs3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [2.2, 0.0, 0.0]

- selected_epoch: 3
- train_images: 454
- lr: 0.0001
- effective_batch: 16
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 81.98 | 78.5 | 85.3 | 73.94 | 81.86 | 70.68 | 47.6 | 74.6 | 89.8 | 64.8 |
| holdout_val | prior-corrected | 455 | 82.64 | 79.1 | 85.9 | 78.01 | 82.49 | 80.21 | 88.1 | 62.7 | 89.8 | 64.8 |
| official_val | raw | 500 | 82.2 | 78.8 | 85.4 | 75.95 | 82.49 | 79.08 | 78.8 | 70.8 | 87.6 | 61.8 |
| official_val | prior-corrected | 500 | 78.4 | 74.6 | 81.8 | 69.24 | 78.85 | 79.35 | 97.0 | 53.5 | 87.6 | 61.8 |
