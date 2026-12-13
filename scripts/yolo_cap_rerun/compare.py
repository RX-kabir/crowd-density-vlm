"""Old vs new Experiment B scores after re-running the images whose YOLO count was cut at 300.

For each file in rerun_answers/, the answers for the changed images replace the original ones; every other
image keeps its original answer (same prompt, same count). "Old" is read from the git commit that holds the
capped-count results, so this still works after apply_rerun.py has updated the CSVs.

Usage:  python scripts/yolo_cap_rerun/compare.py
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from summarize_results import metrics  # noqa: E402
from apply_rerun import conditions, original, result_files  # noqa: E402

rows = []
for model, cond, cot, path in conditions():   # cot = Gemma 4 chain of thought (400 images, sampled)
    old = original(result_files(model, cond, cot)[0])
    rerun = pd.read_csv(path)
    changed = rerun[~rerun.is_control].set_index("test_filename")
    check = rerun[rerun.is_control]

    new = old.set_index("test_filename").copy()
    assert changed.index.isin(new.index).all()
    before = new.loc[changed.index]
    for col in ("yolo_predicted_count", "predicted_count", "predicted_density"):
        new[col] = new[col].astype(float)
        new.loc[changed.index, col] = changed[col].astype(float)
    new = new.reset_index()

    o, n = metrics(old), metrics(new)
    row = dict(model=model, condition=cond + cot,
               check_match=int(check.same_as_before.sum()), check_total=len(check),
               changed_images=len(changed),
               answers_changed=int((before.predicted_count.astype(float)
                                    != changed.predicted_count.astype(float)).sum()),
               copied_new_count=int((changed.predicted_count == changed.yolo_predicted_count).sum()))
    for key in ("n_valid_counts", "MAE", "RMSE", "MAPE_pct", "density_accuracy_pct", "density_f1_pct"):
        row[f"old_{key}"], row[f"new_{key}"] = round(o[key], 2), round(n[key], 2)
    rows.append(row)

result = pd.DataFrame(rows)
result.to_csv(HERE / "rerun_answers" / "comparison.csv", index=False)
print(result.T.to_string(header=False))
