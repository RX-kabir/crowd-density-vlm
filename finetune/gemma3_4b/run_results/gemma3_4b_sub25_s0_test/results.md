# gemma3-4b LoRA adapter gemma3_4b_sub25_s0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.8, 0.0, 0.0]

- selected_epoch: loaded adapter
- adapter: runs/gemma3_4b_sub25_s0/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.3 | 80.0 | 86.4 | 78.07 | 83.35 | 76.29 | 66.7 | 72.0 | 90.2 | 64.8 |
| holdout_val | prior-corrected | 455 | 82.86 | 79.3 | 86.2 | 77.89 | 82.74 | 79.81 | 85.7 | 63.6 | 90.2 | 64.8 |
| official_val | raw | 500 | 80.6 | 77.0 | 83.8 | 72.95 | 80.66 | 80.48 | 93.9 | 58.3 | 89.2 | 63.8 |
| official_val | prior-corrected | 500 | 78.6 | 74.8 | 82.0 | 68.98 | 78.73 | 78.16 | 93.9 | 51.4 | 89.2 | 63.8 |
| test | raw | 1600 | 81.81 | 79.9 | 83.7 | 73.57 | 81.94 | 71.8 | 59.0 | 64.8 | 91.6 | 67.2 |
| test | prior-corrected | 1600 | 82.69 | 80.8 | 84.5 | 75.5 | 82.71 | 74.57 | 72.1 | 60.0 | 91.6 | 67.2 |
