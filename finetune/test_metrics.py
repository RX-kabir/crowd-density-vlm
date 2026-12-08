"""Checks finetune/metrics.py against numbers already published in this repo (Gemma 4 direct results, 1,600 images)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "gemma4"
cases = {   # file -> (accuracy, weighted F1) published in the findings files
    "Zero_Shot_Density/gemma4_experiment_A_zeroshot_densitydef_evaluated.csv": (78.56, 77.04),
    "Zero_Shot_Density/gemma4_experiment_B_zeroshot_densitydef_evaluated.csv": (78.19, 76.49),
    "Zero_Shot/gemma4_experiment_A_zeroshot_evaluated.csv": (73.50, 69.07),
    "Five_Shot/gemma4_experiment_A_evaluated.csv": (76.50, 77.74),
    "Five_Shot/gemma4_experiment_B_evaluated.csv": (73.69, 75.42),
}
bad = 0
for f, (acc, f1) in cases.items():
    d = pd.read_csv(G / f)
    r = M.evaluate(d.crowd_density, d.predicted_density)
    ok = abs(r["accuracy"] - acc) < 0.006 and abs(r["f1_w"] - f1) < 0.006
    bad += not ok
    print(f"{'OK ' if ok else 'BAD'} {f.split('/')[1][:48]:48} acc {r['accuracy']:.2f} (pub {acc})  F1w {r['f1_w']:.2f} (pub {f1})  macroF1 {r['f1_macro']:.1f}  recall L/M/H {r['recall_Low']:.0f}/{r['recall_Medium']:.0f}/{r['recall_High']:.0f}  unparsed {r['unparsed']}")

a = pd.read_csv(G / "Zero_Shot_Density/gemma4_experiment_A_zeroshot_densitydef_evaluated.csv")
z = pd.read_csv(G / "Zero_Shot/gemma4_experiment_A_zeroshot_evaluated.csv")
m = a.merge(z, on="test_filename", suffixes=("_d", "_z"))
na, nb, p = M.mcnemar_exact(m.crowd_density_d, m.predicted_density_d, m.predicted_density_z)
base, pb = M.vs_always_high(a.crowd_density, a.predicted_density)
lo, hi = M.bootstrap_ci(a.crowd_density, a.predicted_density)
print(f"McNemar definition vs none (zero-shot A): only-definition-right {na}, only-none-right {nb}, p={p:.2g}  (published: +5.06 pts, p=1.7e-12)")
print(f"always-High baseline {base:.2f}%, binomial p of the definition run vs it: {pb:.2g}; bootstrap 95% CI of accuracy {lo:.1f}-{hi:.1f}")
print("confusion (rows truth L/M/H):\n", M.confusion(a.crowd_density, a.predicted_density))

# prior correction sanity check on synthetic log-probabilities: a model biased toward High should be corrected
rng = np.random.default_rng(0)
t = rng.choice(3, 3000, p=[.13, .2, .67])
lp = rng.normal(0, 1, (3000, 3)); lp[np.arange(3000), t] += 1.5; lp[:, 2] += 1.2
b = M.fit_class_bias(lp, t)
print("synthetic: balanced acc before", round(np.mean([(lp.argmax(1)[t==k]==k).mean() for k in range(3)]), 3),
      "after", round(np.mean([(M.apply_class_bias(lp, b)[t==k]==k).mean() for k in range(3)]), 3), "bias", b.round(2))
sys.exit(1 if bad else 0)
