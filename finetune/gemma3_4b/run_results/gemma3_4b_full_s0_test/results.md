# gemma3-4b LoRA adapter gemma3_4b_full_s0

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [1.5, 0.0, 0.0]

- selected_epoch: loaded adapter
- adapter: runs/gemma3_4b_full_s0/best_adapter
- train_images: none (adapter scored)
- lr: 0.0001
- effective_batch: 16
- test_evaluated: True

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 83.08 | 79.6 | 86.4 | 79.08 | 83.76 | 81.44 | 78.6 | 81.4 | 84.4 | 57.1 |
| holdout_val | prior-corrected | 455 | 83.3 | 79.6 | 86.8 | 79.87 | 83.89 | 84.79 | 92.9 | 77.1 | 84.4 | 57.1 |
| official_val | raw | 500 | 78.4 | 74.6 | 81.8 | 70.74 | 79.32 | 79.33 | 90.9 | 63.2 | 83.9 | 58.0 |
| official_val | prior-corrected | 500 | 77.0 | 73.2 | 80.6 | 68.34 | 78.07 | 78.49 | 93.9 | 57.6 | 83.9 | 58.0 |
| test | raw | 1600 | 80.88 | 78.9 | 82.8 | 75.22 | 82.14 | 76.51 | 66.2 | 78.7 | 84.6 | 58.6 |
| test | prior-corrected | 1600 | 80.69 | 78.8 | 82.6 | 74.87 | 81.84 | 77.25 | 77.0 | 70.2 | 84.6 | 58.6 |
