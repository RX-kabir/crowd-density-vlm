# gemma4-12b LoRA r16 subset100 seed0 epochs3

Prior correction offsets (Low, Medium, High) fitted on holdout_val: [0.0, 0.0, 0.0]

- selected_epoch: 3
- adapter: None
- train_images: 1817
- lr: 0.0001
- effective_batch: 16
- test_evaluated: False

| role | variant | n | accuracy | ci95_low | ci95_high | f1_macro | f1_weighted | balanced_acc | recall_low | recall_medium | recall_high | pct_predicted_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holdout_val | raw | 455 | 87.69 | 84.6 | 90.5 | 83.98 | 87.77 | 83.99 | 81.0 | 78.8 | 92.2 | 64.0 |
| holdout_val | prior-corrected | 455 | 87.69 | 84.6 | 90.5 | 83.98 | 87.77 | 83.99 | 81.0 | 78.8 | 92.2 | 64.0 |
| official_val | raw | 500 | 81.8 | 78.4 | 85.2 | 74.89 | 82.18 | 80.82 | 87.9 | 66.7 | 87.9 | 61.4 |
| official_val | prior-corrected | 500 | 81.8 | 78.4 | 85.2 | 74.89 | 82.18 | 80.82 | 87.9 | 66.7 | 87.9 | 61.4 |
