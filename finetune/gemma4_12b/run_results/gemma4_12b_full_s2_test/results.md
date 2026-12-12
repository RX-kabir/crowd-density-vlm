# gemma4-12b LoRA adapter gemma4_12b_full_s2

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.2, 0.8, 0.0]

- selected_epoch: loaded adapter
- adapter: /workspace/runs/gemma4_12b_full_s2/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 86.81 | 83.7 | 89.7 | 81.35 | 86.41 | 79.97 | 76.2 | 67.8 | 95.9 | 69.0 |
| holdout_val | prior-corrected | 455 | 87.91 | 85.1 | 90.8 | 83.03 | 87.88 | 82.91 | 78.6 | 76.3 | 93.9 | 65.3 |
| official_val | raw | 500 | 84.2 | 80.8 | 87.4 | 75.71 | 84.31 | 81.55 | 87.9 | 63.9 | 92.9 | 64.8 |
| official_val | prior-corrected | 500 | 82.2 | 78.8 | 85.6 | 73.53 | 82.47 | 80.13 | 87.9 | 61.8 | 90.7 | 63.4 |
| test | raw | 1600 | 83.94 | 82.1 | 85.7 | 76.02 | 83.89 | 74.26 | 64.9 | 64.1 | 93.8 | 68.1 |
| test | prior-corrected | 1600 | 83.94 | 82.2 | 85.7 | 76.73 | 84.21 | 75.73 | 66.2 | 68.9 | 92.1 | 65.9 |
