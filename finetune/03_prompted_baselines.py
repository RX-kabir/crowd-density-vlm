"""Phase 1, step 4: the prompted (not fine-tuned) image-only results that fine-tuning has to beat.

Reads the saved Experiment A (image only) result CSVs of the two models that will be fine-tuned and recomputes the density
metrics with finetune/metrics.py. Writes finetune/splits/prompted_baselines.csv.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    ("Gemma 3 4B", "5-shot", "gemma/Five_Shot/gemma_experiment_A_evaluated.csv"),
    ("Gemma 3 4B", "zero-shot", "gemma/Zero_Shot/gemma_experiment_A_zeroshot_evaluated.csv"),
    ("Gemma 3 4B", "zero-shot + definition", "gemma/Zero_Shot_Density/gemma_experiment_A_zeroshot_densitydef_evaluated.csv"),
    ("Gemma 4 12B", "5-shot", "gemma4/Five_Shot/gemma4_experiment_A_evaluated.csv"),
    ("Gemma 4 12B", "zero-shot", "gemma4/Zero_Shot/gemma4_experiment_A_zeroshot_evaluated.csv"),
    ("Gemma 4 12B", "zero-shot + definition", "gemma4/Zero_Shot_Density/gemma4_experiment_A_zeroshot_densitydef_evaluated.csv"),
]
rows = []
for model, cond, f in FILES:
    p = ROOT / f
    if not p.exists():
        print("missing", f)
        continue
    d = pd.read_csv(p)
    r = M.evaluate(d.crowd_density, d.predicted_density)
    lo, hi = M.bootstrap_ci(d.crowd_density, d.predicted_density)
    rows.append({"model": model, "prompt": cond, "n": r["n"], "accuracy": round(r["accuracy"], 2), "ci95_low": round(lo, 1), "ci95_high": round(hi, 1),
                 "f1_weighted": round(r["f1_w"], 2), "f1_macro": round(r["f1_macro"], 2), "balanced_acc": round(r["balanced_accuracy"], 2),
                 "recall_low": round(r["recall_Low"], 1), "recall_medium": round(r["recall_Medium"], 1), "recall_high": round(r["recall_High"], 1),
                 "pct_predicted_high": round(r["predicted_High_pct"], 1)})
out = pd.DataFrame(rows)
out.loc[len(out)] = {"model": "always answer High", "prompt": "-", "n": 1600, "accuracy": 66.44, "f1_macro": 26.6, "balanced_acc": 33.3,
                     "recall_low": 0, "recall_medium": 0, "recall_high": 100, "pct_predicted_high": 100}
out.to_csv(ROOT / "finetune" / "splits" / "prompted_baselines.csv", index=False)
print(out.to_string(index=False))
