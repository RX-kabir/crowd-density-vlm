# gemma3-4b LoRA adapter gemma3_4b_sub25_s1

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.5, 0.3, 0.0]

- selected_epoch: loaded adapter
- adapter: runs/gemma3_4b_sub25_s1/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 81.54 | 77.8 | 85.1 | 73.92 | 81.2 | 72.16 | 61.9 | 62.7 | 91.9 | 67.7 |
| holdout_val | prior-corrected | 455 | 83.08 | 79.6 | 86.4 | 77.65 | 82.97 | 79.93 | 85.7 | 63.6 | 90.5 | 64.8 |
| official_val | raw | 500 | 80.8 | 77.2 | 84.2 | 73.07 | 81.0 | 80.84 | 93.9 | 59.7 | 88.9 | 63.0 |
| official_val | prior-corrected | 500 | 78.0 | 74.2 | 81.4 | 68.53 | 78.47 | 78.89 | 97.0 | 52.1 | 87.6 | 61.8 |
| test | raw | 1600 | 83.25 | 81.4 | 85.1 | 75.87 | 83.28 | 73.95 | 64.4 | 64.8 | 92.7 | 68.0 |
| test | prior-corrected | 1600 | 82.81 | 81.0 | 84.6 | 75.95 | 82.96 | 76.01 | 77.0 | 60.3 | 90.7 | 65.7 |
