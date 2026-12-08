"""Phase 1, step 2: build the fixed data split used by every fine-tuning run.

Roles (one row per image, written to finetune/splits/manifest.csv):
  fit          80% of the official train images, stratified by density label  -> the model is trained on these
  holdout_val  20% of the official train images, same stratification          -> choose epoch / hyper-parameters / prior correction
  official_val the 500 official val images                                    -> second check, never trained on
  test         the 1,600 test images                                          -> used ONCE at the end (same images as all earlier results)

Nested learning-curve subsets of `fit` (stratified, 25% inside 50% inside 100%) are flagged by in_25 / in_50.
Only the density label (crowd_density: 0 Low, 1 Medium, 2 High) is a training target. total_count and scene_type are
kept for analysis only; the `confusion` column of train.csv is ignored.

Usage: python -I finetune/02_make_split.py [path/to/JHU-CROWD++]      (deterministic: seed 42)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "JHU-CROWD++"
OUT = ROOT / "finetune" / "splits"
OUT.mkdir(parents=True, exist_ok=True)


def load(split):
    df = pd.read_csv(DATA / split / f"{split}.csv", dtype={"filename": str})
    df["id"] = df["filename"].str.zfill(4)
    df["source_split"] = split
    df["image"] = df["id"].map(lambda i: f"{split}/images/{i}.jpg")
    return df[["id", "source_split", "image", "crowd_density", "total_count", "scene_type"]]


train, val, test = load("train"), load("val"), load("test")

fit, hold = train_test_split(train, test_size=0.20, random_state=SEED, stratify=train.crowd_density)
fit, hold = fit.copy(), hold.copy()
fit["role"], hold["role"] = "fit", "holdout_val"

# nested learning-curve subsets of the fit set
fit50, _ = train_test_split(fit, train_size=0.50, random_state=SEED, stratify=fit.crowd_density)
fit25, _ = train_test_split(fit50, train_size=0.50, random_state=SEED, stratify=fit50.crowd_density)
fit["in_50"] = fit.id.isin(fit50.id)
fit["in_25"] = fit.id.isin(fit25.id)
for d in (hold,):
    d["in_50"] = d["in_25"] = False

val = val.assign(role="official_val", in_50=False, in_25=False)
test = test.assign(role="test", in_50=False, in_25=False)
man = pd.concat([fit, hold, val, test], ignore_index=True)
man = man.sort_values(["role", "id"]).reset_index(drop=True)
man.to_csv(OUT / "manifest.csv", index=False)

# --- checks -----------------------------------------------------------------------------------------------
assert man.groupby("source_split").id.apply(lambda s: s.is_unique).all()
assert not set(fit.id) & set(hold.id), "fit and holdout overlap"
assert len(fit) + len(hold) == len(train) == 2272
assert set(fit25.id) <= set(fit50.id) <= set(fit.id)
assert (man[man.role == "test"].shape[0], man[man.role == "official_val"].shape[0]) == (1600, 500)

lines = ["role,n,low,medium,high,pct_high,median_count,street_pct"]
for role in ["fit", "holdout_val", "official_val", "test"]:
    g = man[man.role == role]
    c = g.crowd_density.value_counts().reindex([0, 1, 2]).fillna(0).astype(int)
    lines.append(f"{role},{len(g)},{c[0]},{c[1]},{c[2]},{100*c[2]/len(g):.1f},{int(g.total_count.median())},{100*(g.scene_type=='street').mean():.1f}")
for name, sub in (("fit_50", fit[fit.in_50]), ("fit_25", fit[fit.in_25])):
    c = sub.crowd_density.value_counts().reindex([0, 1, 2]).fillna(0).astype(int)
    lines.append(f"{name},{len(sub)},{c[0]},{c[1]},{c[2]},{100*c[2]/len(sub):.1f},{int(sub.total_count.median())},{100*(sub.scene_type=='street').mean():.1f}")
(OUT / "split_summary.csv").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
print(f"\nwrote {OUT / 'manifest.csv'} ({len(man)} rows) and split_summary.csv, seed {SEED}")

# the stratification is on density only: confirm scene types are not badly unbalanced between fit and holdout
st = pd.crosstab(man[man.role.isin(["fit", "holdout_val"])].scene_type, man[man.role.isin(["fit", "holdout_val"])].role, normalize="columns").mul(100).round(1)
st["diff"] = (st.fit - st.holdout_val).abs()
print("\nlargest scene-type share differences fit vs holdout (percentage points):")
print(st.sort_values("diff", ascending=False).head(5).to_string())
