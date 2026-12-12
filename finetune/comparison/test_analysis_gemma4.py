"""Test-set results (1,600 images) of the Gemma 4 12B runs, against Gemma 3 4B, ConvNeXt-tiny and the prompted models.

Read-only on the run folders. Run from the repository root:  python -I finetune/comparison/test_analysis_gemma4.py
Writes finetune/comparison/test_results_per_run_gemma4.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
FT = ROOT / "finetune"
sys.path.insert(0, str(FT))
import metrics as M  # noqa: E402

DIRS = [FT / d / "run_results" for d in ("gemma4_12b", "gemma3_4b", "convnext")]
RUN = {p.name: p for d in DIRS for p in d.iterdir() if p.is_dir()}

G4_25 = [f"gemma4_12b_sub25_s{i}" for i in range(3)]
G4_ALL = [f"gemma4_12b_full_s{i}" for i in range(3)]
G4_UN = ["gemma4_12b_untuned"]
G3_25 = [f"gemma3_4b_sub25_s{i}" for i in range(3)]
G3_ALL = [f"gemma3_4b_full_s{i}" for i in range(3)]
G3_UN = ["gemma3_4b_untuned"]
CN_ALL = [f"convnext_dev_s{i}" for i in range(5)]
CN_25 = [f"convnext_sub25_s{i}" for i in range(3)]
GROUPS = {
    "Gemma 4 12B untuned": G4_UN, "Gemma 4 12B 25%": G4_25, "Gemma 4 12B all": G4_ALL,
    "Gemma 3 4B untuned": G3_UN, "Gemma 3 4B 25%": G3_25, "Gemma 3 4B all": G3_ALL,
    "ConvNeXt-tiny 25%": CN_25, "ConvNeXt-tiny all": CN_ALL,
}


def mrows(name):
    return pd.read_csv(RUN[name] / "metrics.csv").set_index(["role", "variant"])


# 1. reloaded adapters must reproduce the validation figures of the training run
print("== 1. reproduction: *_test vs training run (holdout / official val, accuracy and macro-F1, raw and corrected)")
bad = n = 0
for run in G4_25 + G4_ALL:
    a, b = mrows(run + "_test"), mrows(run)
    for role in ("holdout_val", "official_val"):
        for var in ("raw", "prior-corrected"):
            for col in ("accuracy", "f1_macro"):
                n += 1
                if abs(a.loc[(role, var), col] - b.loc[(role, var), col]) > 0.05:
                    bad += 1
                    print(f"  DIFF {run} {role} {var} {col}: {a.loc[(role, var), col]} vs {b.loc[(role, var), col]}")
print(f"  mismatches: {bad} of {n}")

# 2. per-run test table
y = ids = None
preds, rows = {}, []
for run in [r for g in GROUPS.values() for r in g]:
    p = pd.read_csv(RUN[run + "_test"] / "preds_test.csv", dtype={"id": str}).sort_values("id").reset_index(drop=True)
    if y is None:
        y, ids = p.label.values, p.id.values
    assert len(p) == 1600 and (p.id.values == ids).all() and (p.label.values == y).all(), run
    preds[run] = p
    for var, col in (("raw", "pred"), ("corr", "pred_corrected")):
        r = M.evaluate(y, p[col])
        lo, hi = M.bootstrap_ci(y, p[col])
        rows.append(dict(run=run, var=var, acc=r["accuracy"], lo=lo, hi=hi, f1=r["f1_macro"], bal=r["balanced_accuracy"],
                         rL=r["recall_Low"], rM=r["recall_Medium"], rH=r["recall_High"], pH=r["predicted_High_pct"]))
R = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print("\n== 2. test, Gemma 4 runs")
print(R[R.run.str.startswith("gemma4")].round(2).to_string(index=False))
R[R.run.str.startswith("gemma4")].round(2).to_csv(FT / "comparison" / "test_results_per_run_gemma4.csv", index=False)


def vals(runs, col="acc", var="raw"):
    return R[(R["var"] == var) & R.run.isin(runs)][col].values


print("\n== 3. groups: mean (sd over seeds)")
for var in ("raw", "corr"):
    for name, runs in GROUPS.items():
        cells = []
        for col in ("acc", "f1", "bal"):
            v = vals(runs, col, var)
            cells.append(f"{col} {v.mean():.2f}" + (f" ({v.std(ddof=1):.2f})" if len(v) > 1 else ""))
        rec = "/".join(f"{vals(runs, c, var).mean():.1f}" for c in ("rL", "rM", "rH"))
        print(f"  {var:4s} {name:22s} n={len(runs)} | " + " | ".join(cells) + f" | recall {rec}")

print("\n== 4. Welch t-test, seeds as the unit (raw)")
for a, b in (("Gemma 4 12B 25%", "Gemma 3 4B 25%"), ("Gemma 4 12B all", "Gemma 3 4B all"),
             ("Gemma 4 12B all", "Gemma 4 12B 25%"), ("Gemma 4 12B 25%", "ConvNeXt-tiny 25%"),
             ("Gemma 4 12B 25%", "ConvNeXt-tiny all"), ("Gemma 4 12B all", "ConvNeXt-tiny all")):
    for col in ("acc", "f1"):
        x, z = vals(GROUPS[a], col), vals(GROUPS[b], col)
        print(f"  {col:3s} {a} {x.mean():.2f} vs {b} {z.mean():.2f}: diff {x.mean() - z.mean():+.2f}, p = {stats.ttest_ind(x, z, equal_var=False).pvalue:.3f}")

print("\n== 5. exact McNemar, raw: only-first-right / only-second-right / p")


def mc(a, b):
    return M.mcnemar_exact(y, preds[a].pred.values, preds[b].pred.values)


for label, A, B in (("G4 25% vs G3 25%", G4_25, G3_25), ("G4 all vs G3 all", G4_ALL, G3_ALL),
                    ("G4 all vs ConvNeXt all", G4_ALL, CN_ALL), ("G4 25% vs ConvNeXt all", G4_25, CN_ALL),
                    ("G4 all vs G4 25%", G4_ALL, G4_25)):
    res = [mc(a, b) for a in A for b in B]
    print(f"  {label:24s} all {len(res)} seed pairs: first better in {sum(r[0] > r[1] for r in res)}, "
          f"p < 0.05 and first better in {sum(r[0] > r[1] and r[2] < 0.05 for r in res)}, "
          f"p < 0.05 and second better in {sum(r[1] > r[0] and r[2] < 0.05 for r in res)}, p {min(r[2] for r in res):.3g}-{max(r[2] for r in res):.3g}")
for run in G4_25 + G4_ALL:
    print(f"  {run} vs untuned Gemma 4: %d / %d  p=%.2g" % mc(run, "gemma4_12b_untuned"))


def load_prompted(path):
    d = pd.read_csv(ROOT / path)
    d["id"] = d.test_filename.astype(int)
    d = d.set_index("id").loc[ids.astype(int)]
    assert (d.crowd_density.values == y).all()
    return pd.to_numeric(d.predicted_density, errors="coerce").fillna(-1).astype(int).values


PROMPTED = {
    "GPT 0-shot+def": "gpt/Zero_Shot_Density/gpt_experiment_A_zeroshot_densitydef_evaluated.csv",
    "Gemma 4 0-shot+def": "gemma4/Zero_Shot_Density/gemma4_experiment_A_zeroshot_densitydef_evaluated.csv",
    "Sonnet 0-shot+def": "claude_sonnet/Zero_Shot_Density/sonnet_experiment_A_zeroshot_densitydef_evaluated.csv",
    "Gemma 4 5-shot": "gemma4/Five_Shot/gemma4_experiment_A_evaluated.csv",
}
PP = {k: load_prompted(v) for k, v in PROMPTED.items()}
print("\n== 6. exact McNemar against prompted results (only fine-tuned right / only prompted right / p)")
for run in G4_25 + G4_ALL:
    print(" ", run)
    for k, v in PP.items():
        print(f"     vs {k:20s} %4d / %4d  p=%.2g" % M.mcnemar_exact(y, preds[run].pred.values, v))

print("\n== 7. vs always-High (one-sided binomial)")
for run in G4_UN + G4_25 + G4_ALL:
    base, p = M.vs_always_high(y, preds[run].pred)
    print(f"  {run:24s} acc {100 * np.mean(preds[run].pred.values == y):.2f} vs {base:.2f}: p={p:.2g}")

print("\n== 8. mean confusion matrices (rows true L/M/H, columns predicted)")
for name in ("Gemma 4 12B untuned", "Gemma 4 12B 25%", "Gemma 4 12B all"):
    cm = sum(M.confusion(y, preds[r].pred.values) for r in GROUPS[name])
    print(name)
    print((np.asarray(cm) / len(GROUPS[name])).round(0).astype(int))

print("\n== 9. holdout / official val / test accuracy (raw)")
for run in G4_UN + G4_25 + G4_ALL:
    m = mrows(run + "_test")
    print(f"  {run:24s} holdout {m.loc[('holdout_val', 'raw'), 'accuracy']:.2f} official {m.loc[('official_val', 'raw'), 'accuracy']:.2f} test {m.loc[('test', 'raw'), 'accuracy']:.2f}")
for name, runs in GROUPS.items():
    if name.startswith("Gemma 4"):
        o = [mrows(r + "_test").loc[("official_val", "raw"), "accuracy"] for r in runs]
        print(f"  mean official val {name}: {np.mean(o):.2f}")

print("\n== 10. prior correction effect on test (corr - raw)")
for run in G4_UN + G4_25 + G4_ALL:
    a, b = R[(R.run == run) & (R["var"] == "raw")].iloc[0], R[(R.run == run) & (R["var"] == "corr")].iloc[0]
    print(f"  {run:24s} {b.acc - a.acc:+.2f} acc, {b.f1 - a.f1:+.2f} F1")

print("\n== 11. training time per run (from history.json)")
import json  # noqa: E402
for run in G4_25 + G4_ALL:
    h = json.loads((RUN[run] / "history.json").read_text())
    print(f"  {run:24s}", json.dumps(h)[:400])
