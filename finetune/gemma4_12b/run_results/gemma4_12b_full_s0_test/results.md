# gemma4-12b LoRA adapter gemma4_12b_full_s0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.0, 0.0, 0.0]

- selected_epoch: loaded adapter
- adapter: /workspace/runs/gemma4_12b_full_s0/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 87.69 | 84.6 | 90.5 | 83.98 | 87.77 | 83.99 | 81.0 | 78.8 | 92.2 | 64.0 |
| holdout_val | prior-corrected | 455 | 87.69 | 84.6 | 90.5 | 83.98 | 87.77 | 83.99 | 81.0 | 78.8 | 92.2 | 64.0 |
| official_val | raw | 500 | 81.8 | 78.4 | 85.2 | 74.89 | 82.18 | 80.82 | 87.9 | 66.7 | 87.9 | 61.4 |
| official_val | prior-corrected | 500 | 81.8 | 78.4 | 85.2 | 74.89 | 82.18 | 80.82 | 87.9 | 66.7 | 87.9 | 61.4 |
| test | raw | 1600 | 83.38 | 81.6 | 85.2 | 76.32 | 83.75 | 75.26 | 63.5 | 71.1 | 91.2 | 65.3 |
| test | prior-corrected | 1600 | 83.38 | 81.6 | 85.2 | 76.32 | 83.75 | 75.26 | 63.5 | 71.1 | 91.2 | 65.3 |
