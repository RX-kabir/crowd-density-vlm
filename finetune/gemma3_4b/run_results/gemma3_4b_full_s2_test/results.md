# gemma3-4b LoRA adapter gemma3_4b_full_s2

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [3.0, 1.4, 0.0]

- selected_epoch: loaded adapter
- adapter: runs/gemma3_4b_full_s2/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 84.62 | 81.1 | 87.7 | 77.0 | 84.33 | 75.1 | 61.9 | 69.5 | 93.9 | 67.3 |
| holdout_val | prior-corrected | 455 | 85.71 | 82.4 | 88.8 | 80.54 | 85.9 | 82.64 | 83.3 | 73.7 | 90.8 | 62.6 |
| official_val | raw | 500 | 84.6 | 81.4 | 87.8 | 76.97 | 84.68 | 81.49 | 84.8 | 67.4 | 92.3 | 64.8 |
| official_val | prior-corrected | 500 | 79.2 | 75.6 | 82.6 | 70.11 | 79.96 | 78.98 | 90.9 | 59.0 | 87.0 | 60.4 |
| test | raw | 1600 | 83.88 | 82.0 | 85.6 | 75.01 | 83.77 | 72.98 | 56.8 | 67.9 | 94.3 | 68.2 |
| test | prior-corrected | 1600 | 83.94 | 82.1 | 85.8 | 77.18 | 84.41 | 77.41 | 71.2 | 70.5 | 90.6 | 63.8 |
