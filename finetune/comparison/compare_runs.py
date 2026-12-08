"""Compare the fine-tuning runs in finetune/gemma3_4b/run_results and finetune/convnext/run_results on holdout_val and official_val (no test set involved).

Prints per-run results, the seed spread of each configuration, Welch tests between configurations (runs as the unit),
exact McNemar tests between single runs, ensembles of seeds, confusion matrices and accuracy by true-count band.
Read-only: it only reads preds_*.csv.

  python -I finetune/comparison/compare_runs.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
FT = HERE.parent   # finetune/
sys.path.insert(0, str(FT))
import metrics as M  # noqa: E402

RES = [FT / "gemma3_4b" / "run_results", FT / "convnext" / "run_results"]
R = {p.name: p for d in RES for p in d.iterdir() if p.is_dir()}   # run name -> folder
GROUPS = {
    "Gemma 25%": [f"gemma3_4b_sub25_s{i}" for i in range(3)],
    "Gemma all": ["gemma3_4b_full_s0"],
    "ConvNeXt-tiny all": [f"convnext_dev_s{i}" for i in range(5)],
    "ConvNeXt-tiny 25%": [f"convnext_sub25_s{i}" for i in range(3)],
    "ConvNeXt-small all": ["convnext_small_s0"],
    "ConvNeXt-base all": ["convnext_base_s0"],
}
RUNS = [r for g in GROUPS.values() for r in g]
ROLES = ("holdout_val", "official_val")
P = {r: {role: pd.read_csv(R[r] / f"preds_{role}.csv", dtype={"id": str}) for role in ROLES} for r in RUNS}
LP = ["logp_low", "logp_medium", "logp_high"]

for role in ROLES:   # every run must be scored on the same images in the same order
    for r in RUNS[1:]:
        assert (P[r][role].id.values == P[RUNS[0]][role].id.values).all() and (P[r][role].label.values == P[RUNS[0]][role].label.values).all(), (r, role)
print("ids and labels identical across runs: OK")
Y = {role: P[RUNS[0]][role].label.values for role in ROLES}

print("\n== per run (raw predictions)")
tab = {}
for r in RUNS:
    row = {}
    for role in ROLES:
        d = P[r][role]
        e = M.evaluate(d.label.values, d.pred.values)
        lo, hi = M.bootstrap_ci(d.label.values, d.pred.values)
        row[role] = dict(acc=e["accuracy"], f1=e["f1_macro"], bal=e["balanced_accuracy"], rL=e["recall_Low"], rM=e["recall_Medium"], rH=e["recall_High"], lo=lo, hi=hi)
    tab[r] = row
    h, v = row["holdout_val"], row["official_val"]
    print(f"{r:20s} holdout acc {h['acc']:.2f} F1 {h['f1']:.1f} | val acc {v['acc']:.2f} ({v['lo']:.1f}-{v['hi']:.1f}) F1 {v['f1']:.1f} bal {v['bal']:.1f} recall L/M/H {v['rL']:.0f}/{v['rM']:.0f}/{v['rH']:.0f}")

print("\n== per configuration: mean (sd) over seeds")
for g, runs in GROUPS.items():
    cells = []
    for role in ROLES:
        for k in ("acc", "f1", "bal"):
            v = np.array([tab[r][role][k] for r in runs])
            cells.append(f"{role[:4]} {k} {v.mean():.2f}" + (f" ({v.std(ddof=1):.2f})" if len(v) > 1 else ""))
    print(f"{g:19s} n={len(runs)} | " + " | ".join(cells))

print("\n== Welch t-test between configurations, runs as the unit (accuracy)")
for a, b in (("Gemma 25%", "ConvNeXt-tiny 25%"), ("Gemma 25%", "ConvNeXt-tiny all"), ("ConvNeXt-tiny all", "ConvNeXt-tiny 25%")):
    for role in ROLES:
        x = [tab[r][role]["acc"] for r in GROUPS[a]]
        y = [tab[r][role]["acc"] for r in GROUPS[b]]
        t = stats.ttest_ind(x, y, equal_var=False)
        print(f"{role:12s} {a} ({np.mean(x):.2f}) vs {b} ({np.mean(y):.2f}): diff {np.mean(x) - np.mean(y):+.2f}, p = {t.pvalue:.3f}")

print("\n== exact McNemar between single runs (only A right, only B right, p); seed 0 of each configuration")
pairs = [("gemma3_4b_sub25_s0", "convnext_sub25_s0"), ("gemma3_4b_sub25_s1", "convnext_sub25_s1"), ("gemma3_4b_sub25_s2", "convnext_sub25_s2"),
         ("convnext_dev_s0", "gemma3_4b_full_s0"), ("convnext_dev_s1", "gemma3_4b_full_s0"), ("convnext_dev_s4", "gemma3_4b_full_s0"),
         ("convnext_dev_s3", "convnext_dev_s1"), ("convnext_base_s0", "convnext_dev_s0"), ("convnext_small_s0", "convnext_dev_s0")]
for role in ROLES:
    print("--", role)
    for a, b in pairs:
        da, db = P[a][role], P[b][role]
        n_a, n_b, p = M.mcnemar_exact(da.label.values, da.pred.values, db.pred.values)
        print(f"{a:20s} vs {b:20s} {n_a:3d} {n_b:3d}  p = {p:.3f}")


def ens(runs, role):
    return np.mean([P[r][role][LP].values for r in runs], axis=0)


print("\n== ensembles (mean of the log-probabilities; exploratory, nothing was tuned on them)")
sets = {"Gemma 25% x3": GROUPS["Gemma 25%"], "ConvNeXt-tiny all x5": GROUPS["ConvNeXt-tiny all"],
        "ConvNeXt-tiny all x5 + Gemma 25% x3": GROUPS["ConvNeXt-tiny all"] + GROUPS["Gemma 25%"]}
for name, runs in sets.items():
    cells = []
    for role in ROLES:
        e = M.evaluate(Y[role], ens(runs, role).argmax(1))
        cells.append(f"{role[:4]} acc {e['accuracy']:.2f} F1 {e['f1_macro']:.1f} recall {e['recall_Low']:.0f}/{e['recall_Medium']:.0f}/{e['recall_High']:.0f}")
    print(f"{name:38s} " + " | ".join(cells))
# the two families averaged with equal weight (one ensemble member per family)
for role in ROLES:
    lp = 0.5 * ens(GROUPS["ConvNeXt-tiny all"], role) + 0.5 * ens(GROUPS["Gemma 25%"], role)
    e = M.evaluate(Y[role], lp.argmax(1))
    print(f"{'equal weight ConvNeXt x5 / Gemma x3':38s} {role[:4]} acc {e['accuracy']:.2f} F1 {e['f1_macro']:.1f}")

print("\n== is the mixed ensemble better than either family alone? (exact McNemar, 8-model ensemble vs each family's ensemble)")
for role in ROLES:
    e8 = ens(GROUPS["ConvNeXt-tiny all"] + GROUPS["Gemma 25%"], role).argmax(1)
    for name in ("ConvNeXt-tiny all", "Gemma 25%"):
        print(f"{role:12s} vs {name:18s} (only ensemble right, only family right, p) {M.mcnemar_exact(Y[role], e8, ens(GROUPS[name], role).argmax(1))}")
print("pairs of one ConvNeXt-tiny (5) + one Gemma 25% (3) run, 15 pairs, accuracy:")
for role in ROLES:
    accs = [M.evaluate(Y[role], ens([c, g], role).argmax(1))["accuracy"] for c in GROUPS["ConvNeXt-tiny all"] for g in GROUPS["Gemma 25%"]]
    print(f"  {role:12s} mean {np.mean(accs):.2f}, min {np.min(accs):.2f}, max {np.max(accs):.2f} (single runs: ConvNeXt {np.mean([tab[r][role]['acc'] for r in GROUPS['ConvNeXt-tiny all']]):.2f}, "
          f"Gemma {np.mean([tab[r][role]['acc'] for r in GROUPS['Gemma 25%']]):.2f})")

print("\n== confusion matrices on official_val (rows = true Low/Medium/High)")
for r in ["gemma3_4b_sub25_s0", "gemma3_4b_full_s0", "convnext_dev_s0", "convnext_sub25_s0", "convnext_base_s0"]:
    print(r)
    print(M.confusion(Y["official_val"], P[r]["official_val"].pred.values))
yv = Y["official_val"]
for gem in GROUPS["Gemma 25%"]:
    for cn in ("convnext_dev_s0", "convnext_dev_s3"):
        a, b = P[cn]["official_val"].pred.values, P[gem]["official_val"].pred.values
        print(f"{cn} vs {gem}: same answer {100 * (a == b).mean():.1f}%, both wrong {((a != yv) & (b != yv)).sum()}")

print("\n== accuracy % by true count (holdout + official val pooled, n = 955)")
bands = [(0, 20), (21, 50), (51, 100), (101, 200), (201, 500), (501, 1000), (1001, 10**9)]
print("bands: 0-20, 21-50, 51-100, 101-200, 201-500, 501-1000, >1000")
for g, runs in GROUPS.items():
    cells = []
    for lo, hi in bands:
        accs = []
        for r in runs:
            d = pd.concat([P[r][role] for role in ROLES])
            m = (d.total_count >= lo) & (d.total_count <= hi)
            accs.append(100 * (d.pred[m] == d.label[m]).mean())
        cells.append(f"{np.mean(accs):.0f}")
    print(f"{g:19s}", " / ".join(cells))
