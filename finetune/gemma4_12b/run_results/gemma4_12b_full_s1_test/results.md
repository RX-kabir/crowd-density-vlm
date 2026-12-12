# gemma4-12b LoRA adapter gemma4_12b_full_s1

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [2.0, 0.3, 0.0]

- selected_epoch: loaded adapter
- adapter: /workspace/runs/gemma4_12b_full_s1/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 87.25 | 84.2 | 90.1 | 81.09 | 87.17 | 79.17 | 64.3 | 79.7 | 93.6 | 65.3 |
| holdout_val | prior-corrected | 455 | 87.69 | 84.6 | 90.5 | 82.56 | 87.7 | 83.82 | 83.3 | 74.6 | 93.6 | 64.6 |
| official_val | raw | 500 | 83.8 | 80.4 | 87.2 | 75.9 | 84.02 | 80.3 | 81.8 | 68.1 | 91.0 | 63.4 |
| official_val | prior-corrected | 500 | 81.2 | 77.6 | 84.6 | 71.32 | 81.63 | 78.97 | 87.9 | 58.3 | 90.7 | 63.0 |
| test | raw | 1600 | 84.12 | 82.4 | 85.9 | 76.86 | 84.42 | 75.64 | 61.3 | 73.7 | 92.0 | 65.6 |
| test | prior-corrected | 1600 | 84.25 | 82.5 | 86.1 | 77.65 | 84.57 | 77.36 | 72.1 | 68.6 | 91.4 | 65.1 |
