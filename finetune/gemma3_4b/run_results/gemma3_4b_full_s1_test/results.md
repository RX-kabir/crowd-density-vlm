# gemma3-4b LoRA adapter gemma3_4b_full_s1

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.3, 0.0, 0.0]

- selected_epoch: loaded adapter
- adapter: runs/gemma3_4b_full_s1/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.52 | 80.0 | 86.6 | 78.13 | 83.23 | 78.11 | 78.6 | 63.6 | 92.2 | 67.0 |
| holdout_val | prior-corrected | 455 | 83.08 | 79.3 | 86.4 | 77.19 | 82.67 | 79.08 | 85.7 | 59.3 | 92.2 | 67.0 |
| official_val | raw | 500 | 81.8 | 78.2 | 85.2 | 71.7 | 81.94 | 76.82 | 78.8 | 59.7 | 92.0 | 65.0 |
| official_val | prior-corrected | 500 | 79.0 | 75.2 | 82.6 | 66.98 | 79.19 | 75.92 | 87.9 | 47.9 | 92.0 | 65.0 |
| test | raw | 1600 | 82.69 | 80.8 | 84.6 | 74.24 | 82.69 | 72.62 | 62.2 | 62.9 | 92.9 | 67.8 |
| test | prior-corrected | 1600 | 82.0 | 80.1 | 83.9 | 72.71 | 81.71 | 72.57 | 73.4 | 51.4 | 92.9 | 67.8 |
