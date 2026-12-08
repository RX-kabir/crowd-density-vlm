import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

"""Test-set results (1,600 images) of every run scored with --final: per-run table, group means, McNemar against the
prompted models, confusion matrices. Read-only. Run from the repository root:  python -I finetune/comparison/test_analysis.py
Writes finetune/comparison/test_results_per_run.csv."""
ROOT = Path(__file__).resolve().parents[2]
FT = ROOT / "finetune"
ALL = {p.name: p for d in (FT / "gemma3_4b" / "run_results", FT / "convnext" / "run_results") for p in d.iterdir() if p.is_dir()}   # run name -> folder
sys.path.insert(0, str(FT))
import metrics as M


def mrows(folder):
    d = pd.read_csv(folder / "metrics.csv")
    return d.set_index(["role", "variant"])

# 1. reproduction check
print("== 1. reproduction: *_test vs original run (holdout / official val, raw acc, F1)")
tests = sorted(n for n in ALL if n.endswith("_test"))
bad = 0
for t in tests:
    o = t[:-5]
    if o.endswith("untuned"):
        continue
    a, b = mrows(ALL[t]), mrows(ALL[o])
    for role in ["holdout_val", "official_val"]:
        for var in ["raw", "prior-corrected"]:
            da = a.loc[(role, var), "accuracy"] - b.loc[(role, var), "accuracy"]
            df = a.loc[(role, var), "f1_macro"] - b.loc[(role, var), "f1_macro"]
            if abs(da) > 0.05 or abs(df) > 0.05:
                bad += 1
                print(f"  DIFF {t} {role} {var}: acc {a.loc[(role,var),'accuracy']} vs {b.loc[(role,var),'accuracy']}, f1 {a.loc[(role,var),'f1_macro']} vs {b.loc[(role,var),'f1_macro']}")
print("  mismatches:", bad, "of", 4 * (len(tests) - 1))
print("  untuned holdout/official raw:")
print(mrows(ALL["gemma3_4b_untuned_test"]).loc[[("holdout_val", "raw"), ("official_val", "raw")], ["accuracy", "f1_macro"]])

# 2. test table
gt = None
preds = {}
rows = []
for t in tests:
    p = pd.read_csv(ALL[t] / "preds_test.csv", dtype={"id": str})
    p = p.sort_values("id").reset_index(drop=True)
    if gt is None:
        gt = p[["id", "label"]]
    assert (p.id.values == gt.id.values).all() and (p.label.values == gt.label.values).all()
    preds[t] = p
    for var, col in [("raw", "pred"), ("corr", "pred_corrected")]:
        r = M.evaluate(p.label, p[col])
        lo, hi = M.bootstrap_ci(p.label, p[col])
        rows.append(dict(run=t[:-5], var=var, acc=r["accuracy"], lo=lo, hi=hi, f1=r["f1_macro"], bal=r["balanced_accuracy"],
                         rL=r["recall_Low"], rM=r["recall_Medium"], rH=r["recall_High"], pH=r["predicted_High_pct"]))
R = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print("\n== 2. test (1,600 images), per run")
print(R.round(2).to_string(index=False))
print("\ntest labels distribution", gt.label.value_counts().sort_index().tolist())

def grp(name, runs, var="raw"):
    s = R[(R["var"] == var) & R.run.isin(runs)]
    print(f"{name:34s} {var:4s} n={len(s)} acc {s.acc.mean():.2f} (sd {s.acc.std(ddof=1) if len(s)>1 else float('nan'):.2f}) "
          f"F1 {s.f1.mean():.2f} (sd {s.f1.std(ddof=1) if len(s)>1 else float('nan'):.2f}) bal {s.bal.mean():.2f} "
          f"recall L/M/H {s.rL.mean():.1f}/{s.rM.mean():.1f}/{s.rH.mean():.1f}")
G = {
    "Gemma LoRA 25% (s0-2)": [f"gemma3_4b_sub25_s{i}" for i in range(3)],
    "Gemma LoRA all (s0-2)": [f"gemma3_4b_full_s{i}" for i in range(3)],
    "Gemma untuned": ["gemma3_4b_untuned"],
    "ConvNeXt-tiny all (s0-4)": [f"convnext_dev_s{i}" for i in range(5)],
    "ConvNeXt-tiny 25% (s0-2)": [f"convnext_sub25_s{i}" for i in range(3)],
}
print("\n== 3. groups")
for v in ["raw", "corr"]:
    for k, r in G.items():
        grp(k, r, v)
    print()

# Welch ConvNeXt all vs Gemma 25%
for var in ["raw"]:
    a = R[(R["var"] == var) & R.run.isin(G["Gemma LoRA 25% (s0-2)"])].acc
    b = R[(R["var"] == var) & R.run.isin(G["ConvNeXt-tiny all (s0-4)"])].acc
    print("Welch Gemma25 vs ConvNeXt all:", stats.ttest_ind(a, b, equal_var=False))
    c = R[(R["var"] == var) & R.run.isin(G["ConvNeXt-tiny 25% (s0-2)"])].acc
    print("Welch Gemma25 vs ConvNeXt 25%:", stats.ttest_ind(a, c, equal_var=False))
    print("Welch ConvNeXt all vs 25%:", stats.ttest_ind(b, c, equal_var=False))

# 4. binomial vs always-High and McNemar between families
y = gt.label.values
print("\n== 4. vs always-High (one-sided binomial) and prompted baselines (McNemar, raw)")
for t in tests:
    base, p = M.vs_always_high(y, preds[t].pred)
    print(f"  {t[:-5]:28s} acc {100*np.mean(preds[t].pred.values==y):.2f} vs always-High {base:.2f}: p={p:.2g}")

def load_prompted(path):
    d = pd.read_csv(ROOT / path)
    d["id"] = d.test_filename.astype(int)
    d = d.set_index("id")
    ids = gt.id.astype(int).values
    d = d.loc[ids]
    pr = pd.to_numeric(d.predicted_density, errors="coerce").fillna(-1).astype(int).values
    assert (d.crowd_density.values == y).all()
    return pr

PROMPTED = {
    "Gemma 4 12B 0-shot+def": "gemma4/Zero_Shot_Density/gemma4_experiment_A_zeroshot_densitydef_evaluated.csv",
    "Gemma 4 12B 5-shot": "gemma4/Five_Shot/gemma4_experiment_A_evaluated.csv",
    "Gemma 3 4B 5-shot": "gemma/Five_Shot/gemma_experiment_A_evaluated.csv",
    "GPT 5-shot": "gpt/Five_Shot/gpt_experiment_A_evaluated.csv",
    "GPT 0-shot": "gpt/Zero_Shot/gpt_experiment_A_zeroshot_evaluated.csv",
    "GPT 0-shot+def": "gpt/Zero_Shot_Density/gpt_experiment_A_zeroshot_densitydef_evaluated.csv",
    "Sonnet 5-shot": "claude_sonnet/Five_Shot/sonnet_experiment_A_evaluated.csv",
    "Sonnet 0-shot": "claude_sonnet/Zero_Shot/sonnet_experiment_A_zeroshot_evaluated.csv",
    "Sonnet 0-shot+def": "claude_sonnet/Zero_Shot_Density/sonnet_experiment_A_zeroshot_densitydef_evaluated.csv",
    "Haiku 5-shot": "claude_haiku/Five_Shot/haiku_experiment_A_evaluated.csv",
    "Haiku 0-shot+def": "claude_haiku/Zero_Shot_Density/haiku_experiment_A_zeroshot_densitydef_evaluated.csv",
}
PP = {k: load_prompted(v) for k, v in PROMPTED.items()}
print("\nprompted baselines (recomputed):")
for k, v in PP.items():
    r = M.evaluate(y, v)
    print(f"  {k:26s} acc {r['accuracy']:.2f} F1 {r['f1_macro']:.2f} recall L/M/H {r['recall_Low']:.0f}/{r['recall_Medium']:.0f}/{r['recall_High']:.0f}")

print("\nMcNemar (fine-tuned raw vs prompted): only-FT-right / only-prompted-right / p")
for t in ["gemma3_4b_sub25_s0_test", "gemma3_4b_sub25_s1_test", "gemma3_4b_sub25_s2_test", "gemma3_4b_full_s0_test", "gemma3_4b_full_s1_test", "gemma3_4b_full_s2_test", "convnext_dev_s0_test", "convnext_dev_s1_test"]:
    print(" ", t[:-5])
    for k, v in PP.items():
        a, b, p = M.mcnemar_exact(y, preds[t].pred.values, v)
        print(f"     vs {k:24s} {a:4d} / {b:4d}  p={p:.2g}")

# Family comparisons (pairwise per seed index and seed-0)
print("\nMcNemar Gemma LoRA vs ConvNeXt, all 15 pairs (Gemma 25% seeds x ConvNeXt all seeds)")
ps = []
for i in range(3):
    for j in range(5):
        a, b, p = M.mcnemar_exact(y, preds[f"gemma3_4b_sub25_s{i}_test"].pred.values, preds[f"convnext_dev_s{j}_test"].pred.values)
        ps.append((i, j, a, b, p))
print("  p range %.3g - %.3g; Gemma-better pairs (a>b): %d of 15" % (min(x[4] for x in ps), max(x[4] for x in ps), sum(x[2] > x[3] for x in ps)))
a, b, p = M.mcnemar_exact(y, preds["gemma3_4b_sub25_s0_test"].pred.values, preds["gemma3_4b_untuned_test"].pred.values)
print("  Gemma25 s0 vs untuned:", a, b, p)
a, b, p = M.mcnemar_exact(y, preds["gemma3_4b_full_s0_test"].pred.values, preds["gemma3_4b_sub25_s0_test"].pred.values)
print("  Gemma full s0 vs Gemma25 s0:", a, b, p)
for i in range(3):
    for j in range(5):
        pass
A=R[(R["var"]=="raw")&R.run.isin(G["Gemma LoRA all (s0-2)"])].acc; B=R[(R["var"]=="raw")&R.run.isin(G["Gemma LoRA 25% (s0-2)"])].acc; C=R[(R["var"]=="raw")&R.run.isin(G["ConvNeXt-tiny all (s0-4)"])].acc
print("Welch Gemma all vs Gemma 25%:", stats.ttest_ind(A,B,equal_var=False)); print("Welch Gemma all vs ConvNeXt all:", stats.ttest_ind(A,C,equal_var=False))

# 5. confusion and accuracy by count
print("\n== 5. confusion (rows true L/M/H, cols pred) summed over runs of each group, raw")
for k, r in G.items():
    cm = np.zeros((3, 3), int)
    for rr in r:
        pr = preds[rr + "_test"].pred.values
        for ti in range(3):
            for pi in range(3):
                cm[ti, pi] += ((y == ti) & (pr == pi)).sum()
    print(k); print((cm / len(r)).round(0).astype(int))

# 6. ensemble observation not needed (no mixing)
# 7. class-wise: prior correction effect on test
print("\n== 6. prior correction effect on test accuracy (corr - raw)")
for t in tests:
    r0 = R[(R.run == t[:-5]) & (R["var"] == "raw")].iloc[0]; r1 = R[(R.run == t[:-5]) & (R["var"] == "corr")].iloc[0]
    print(f"  {t[:-5]:28s} {r1.acc - r0.acc:+.2f} acc, {r1.f1 - r0.f1:+.2f} F1")

# validation vs test generalisation gap
print("\n== 7. official-val vs test accuracy (raw)")
for t in tests:
    m = mrows(ALL[t])
    print(f"  {t[:-5]:28s} holdout {m.loc[('holdout_val','raw'),'accuracy']:.2f} official {m.loc[('official_val','raw'),'accuracy']:.2f} test {m.loc[('test','raw'),'accuracy']:.2f}")
R.round(2).to_csv(FT / "comparison" / "test_results_per_run.csv", index=False)
