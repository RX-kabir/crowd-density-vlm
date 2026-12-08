# gemma3-4b LoRA r16 subset25 seed1 epochs3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.5, 0.3, 0.0]

- selected_epoch: 3
- train_images: 454
- lr: 0.0001
- effective_batch: 16
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 81.54 | 77.8 | 85.1 | 73.92 | 81.2 | 72.16 | 61.9 | 62.7 | 91.9 | 67.7 |
| holdout_val | prior-corrected | 455 | 83.08 | 79.6 | 86.4 | 77.65 | 82.97 | 79.93 | 85.7 | 63.6 | 90.5 | 64.8 |
| official_val | raw | 500 | 80.8 | 77.2 | 84.2 | 73.07 | 81.0 | 80.84 | 93.9 | 59.7 | 88.9 | 63.0 |
| official_val | prior-corrected | 500 | 78.0 | 74.2 | 81.4 | 68.53 | 78.47 | 78.89 | 97.0 | 52.1 | 87.6 | 61.8 |
