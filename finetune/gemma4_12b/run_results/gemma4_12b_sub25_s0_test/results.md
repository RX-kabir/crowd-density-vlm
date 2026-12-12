# gemma4-12b LoRA adapter gemma4_12b_sub25_s0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.0, 0.8, 0.0]

- selected_epoch: loaded adapter
- adapter: /workspace/runs/gemma4_12b_sub25_s0/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 86.81 | 83.5 | 89.7 | 81.12 | 86.37 | 78.78 | 71.4 | 68.6 | 96.3 | 69.7 |
| holdout_val | prior-corrected | 455 | 87.25 | 84.0 | 90.1 | 82.62 | 87.25 | 81.55 | 73.8 | 78.0 | 92.9 | 65.1 |
| official_val | raw | 500 | 84.8 | 81.6 | 87.8 | 77.48 | 84.82 | 81.59 | 84.8 | 67.4 | 92.6 | 65.0 |
| official_val | prior-corrected | 500 | 82.0 | 78.6 | 85.4 | 75.4 | 82.38 | 80.4 | 84.8 | 68.8 | 87.6 | 61.2 |
| test | raw | 1600 | 83.25 | 81.4 | 85.1 | 74.93 | 83.17 | 72.82 | 61.3 | 63.5 | 93.7 | 68.6 |
| test | prior-corrected | 1600 | 82.69 | 80.9 | 84.6 | 75.29 | 83.14 | 74.4 | 61.3 | 71.4 | 90.5 | 64.8 |
