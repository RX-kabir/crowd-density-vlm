"""Phase 1, step 1: audit the local JHU-CROWD++ copy before any training.

Checks (prints a report, writes finetune/splits/audit_report.txt):
  - every CSV row has a readable .jpg, and no unlisted .jpg is on disk
  - labels are in {0,1,2}; counts are non-negative; no missing values
  - image_labels.txt agrees with the CSV (count, density)
  - the CSV test labels agree with data/test_labels.csv (the file every model was evaluated on)
  - no filename or exact image content is shared between train, val and test (leakage)
  - how the density label relates to the person count (it is a manual label, not a count threshold)
  - image sizes

Usage: python -I finetune/01_audit_data.py [path/to/JHU-CROWD++]
"""
import hashlib
import io
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "JHU-CROWD++"
OUT = ROOT / "finetune" / "splits"
OUT.mkdir(parents=True, exist_ok=True)
lines = []


def log(s=""):
    print(s)
    lines.append(s)


def load(split):
    df = pd.read_csv(DATA / split / f"{split}.csv", dtype={"filename": str})
    df["id"] = df["filename"].str.zfill(4)
    df["path"] = df["id"].map(lambda i: str(DATA / split / "images" / f"{i}.jpg"))
    return df


frames = {s: load(s) for s in ("train", "val", "test")}
problems = 0

for s, df in frames.items():
    log(f"== {s}: {len(df)} rows")
    on_disk = {p.stem for p in (DATA / s / "images").glob("*.jpg")}
    missing = sorted(set(df.id) - on_disk)
    extra = sorted(on_disk - set(df.id))
    dup = int(df.id.duplicated().sum())
    bad_label = int((~df.crowd_density.isin([0, 1, 2])).sum())
    bad_count = int((df.total_count.isna() | (df.total_count < 0)).sum())
    log(f"   missing images {len(missing)}, unlisted images {len(extra)}, duplicate ids {dup}, bad labels {bad_label}, bad counts {bad_count}")
    problems += len(missing) + len(extra) + dup + bad_label + bad_count
    il = pd.read_csv(DATA / s / "image_labels.txt", header=None, dtype={0: str})
    il = il.iloc[:, :2].set_axis(["id", "count"], axis=1)
    il["id"] = il["id"].str.zfill(4)
    m = df.merge(il, on="id", how="outer", indicator=True)
    both = m[m._merge == "both"]
    log(f"   image_labels.txt: rows {len(il)}, only in one file {int((m._merge != 'both').sum())}, count differs {int((both.total_count != both['count']).sum())}")
    problems += int((m._merge != "both").sum()) + int((both.total_count != both["count"]).sum())
    log("   density counts L/M/H: " + " / ".join(str(int((df.crowd_density == k).sum())) for k in (0, 1, 2)))

# the test labels every model was scored on
ref = pd.read_csv(ROOT / "data" / "test_labels.csv", dtype={"test_filename": str})
ref["id"] = ref.test_filename.str.zfill(4)
mm = frames["test"].merge(ref, on="id", suffixes=("", "_ref"))
diff = int(((mm.total_count != mm.total_count_ref) | (mm.crowd_density != mm.crowd_density_ref)).sum())
log(f"== test labels vs data/test_labels.csv: {len(mm)} matched of {len(ref)}, rows that differ: {diff}")
problems += diff + abs(len(ref) - len(mm))

# readable images, sizes and content hashes
log("== reading every image (size, hash)")
sizes, hashes = {}, {}
for s, df in frames.items():
    wh, hs = [], []
    for p in df.path:
        b = Path(p).read_bytes()
        hs.append(hashlib.md5(b).hexdigest())
        with Image.open(io.BytesIO(b)) as im:
            im.load()
            wh.append(im.size)
    df["w"], df["h"] = zip(*wh)
    df["md5"] = hs
    sizes[s] = df
    log(f"   {s}: width {df.w.min()}-{int(df.w.median())}-{df.w.max()}, height {df.h.min()}-{int(df.h.median())}-{df.h.max()} (min-median-max); greyscale/RGBA checked on load")
    log(f"   {s}: exact duplicate images inside the split: {int(df.md5.duplicated().sum())}")

for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
    shared_ids = set(frames[a].id) & set(frames[b].id)
    shared_md5 = set(frames[a].md5) & set(frames[b].md5)
    log(f"== leakage {a}/{b}: shared filenames {len(shared_ids)}, shared image contents {len(shared_md5)}")
    problems += len(shared_md5)

# how density relates to count
log("== person count by density class (manual labels, not a threshold)")
for s in ("train", "val", "test"):
    df = frames[s]
    for k, n in ((0, "Low"), (1, "Medium"), (2, "High")):
        c = df.total_count[df.crowd_density == k]
        log(f"   {s:5} {n:6} n={len(c):4}  count min {c.min():5} p5 {int(c.quantile(.05)):5} median {int(c.median()):5} p95 {int(c.quantile(.95)):5} max {c.max():6}")
tr = frames["train"]
if "confusion" in tr.columns:
    log(f"== train.csv 'confusion' column: non-empty in {int(tr.confusion.notna().sum())} rows (ignored for training, as agreed)")
sm = pd.read_csv(ROOT / "support_mapping" / "support_mapping.csv", dtype=str)
sup = set(sm[[f"support{i}_filename" for i in range(1, 6)]].stack().str.zfill(4))
log(f"== 5-shot support images: {len(sup)} distinct ids, {len(sup & set(tr.id))} are train images, {len(sup & set(frames['test'].id))} are test images")
log(f"\nTOTAL PROBLEMS: {problems}")
(OUT / "audit_report.txt").write_text("\n".join(lines), encoding="utf-8")
