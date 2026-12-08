# gemma3-4b LoRA r16 subset100 seed2 epochs3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [3.0, 1.4, 0.0]

- selected_epoch: 2
- adapter: None
- train_images: 1817
- lr: 0.0001
- effective_batch: 16
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 84.62 | 81.1 | 87.7 | 77.0 | 84.33 | 75.1 | 61.9 | 69.5 | 93.9 | 67.3 |
| holdout_val | prior-corrected | 455 | 85.71 | 82.4 | 88.8 | 80.54 | 85.9 | 82.64 | 83.3 | 73.7 | 90.8 | 62.6 |
| official_val | raw | 500 | 84.6 | 81.4 | 87.8 | 76.97 | 84.68 | 81.49 | 84.8 | 67.4 | 92.3 | 64.8 |
| official_val | prior-corrected | 500 | 79.2 | 75.6 | 82.6 | 70.11 | 79.96 | 78.98 | 90.9 | 59.0 | 87.0 | 60.4 |
