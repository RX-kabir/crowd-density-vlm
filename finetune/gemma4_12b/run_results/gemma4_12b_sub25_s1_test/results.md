# gemma4-12b LoRA adapter gemma4_12b_sub25_s1

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.0, 0.0, 0.0]

- selected_epoch: loaded adapter
- adapter: /workspace/runs/gemma4_12b_sub25_s1/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 84.4 | 81.1 | 87.5 | 78.34 | 84.22 | 76.0 | 64.3 | 71.2 | 92.5 | 66.8 |
| holdout_val | prior-corrected | 455 | 84.62 | 81.3 | 87.7 | 79.57 | 84.4 | 79.35 | 78.6 | 66.9 | 92.5 | 66.8 |
| official_val | raw | 500 | 83.6 | 80.2 | 86.8 | 76.29 | 83.79 | 80.32 | 81.8 | 68.8 | 90.4 | 63.4 |
| official_val | prior-corrected | 500 | 82.0 | 78.6 | 85.4 | 73.25 | 82.31 | 80.03 | 87.9 | 61.8 | 90.4 | 63.2 |
| test | raw | 1600 | 83.62 | 81.8 | 85.5 | 75.93 | 83.77 | 74.14 | 59.9 | 69.8 | 92.7 | 67.0 |
| test | prior-corrected | 1600 | 83.94 | 82.1 | 85.8 | 76.74 | 84.05 | 75.51 | 68.5 | 65.4 | 92.7 | 67.0 |
