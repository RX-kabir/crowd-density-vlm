"""Helpers shared by the ConvNeXt and Gemma 3 training scripts (Phase 2).

  load_manifest   the fixed split (finetune/splits/manifest.csv) with absolute image paths
  select_rows     which images a run may use; the test set is only returned with --final
  load_images     decode + squash-resize every image once, in RAM (images are up to 10,000 px wide)
  report          metrics with and without prior correction, per-image prediction files, a results table
  final_guard     refuses a second final (test) evaluation in the same run folder
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402

HERE = Path(__file__).resolve().parent
LABELS = {0: "Low", 1: "Medium", 2: "High"}
PROMPT = "Classify the crowd density in this image as Low, Medium or High. Answer with one word."


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def load_manifest(data_root, with_test=True):
    """with_test=False: the test images need not exist (a pod package without them); roles other than test are always checked."""
    man = pd.read_csv(HERE / "splits" / "manifest.csv", dtype={"id": str})
    man["path"] = man["image"].map(lambda r: str(Path(data_root) / r))
    missing = [p for p, r in zip(man.path, man.role) if (with_test or r != "test") and not Path(p).exists()]
    if missing:
        sys.exit(f"{len(missing)} images from the manifest are missing under {data_root} (first: {missing[0]}). "
                 f"Check --data-root: it must be the folder that contains train/, val/ and test/.")
    return man


def select_rows(man, subset=100, final=False, smoke=False, seed=0):
    """Returns dict role -> DataFrame. `fit` honours the learning-curve subset; test only when final=True."""
    fit = man[man.role == "fit"]
    if subset == 50:
        fit = fit[fit.in_50]
    elif subset == 25:
        fit = fit[fit.in_25]
    out = {"fit": fit, "holdout_val": man[man.role == "holdout_val"], "official_val": man[man.role == "official_val"]}
    if final:
        out["test"] = man[man.role == "test"]
    if smoke:  # tiny stratified-ish sample, only to check that the code runs
        for k in out:
            n = 4 if k == "fit" else 3
            out[k] = pd.concat([out[k][out[k].crowd_density == c].sample(n, random_state=seed) for c in (0, 1, 2)])
    return {k: v.reset_index(drop=True) for k, v in out.items()}


def _load_one(path, size):
    with Image.open(path) as im:
        im.draft("RGB", (size * 2, size * 2))   # fast JPEG down-scaling by 1/2, 1/4, 1/8 (never below 2x the target)
        im = im.convert("RGB").resize((size, size), Image.BICUBIC)   # squash, like the Gemma processor does
        return np.asarray(im, dtype=np.uint8)


def load_images(paths, size, workers=16):
    t = time.time()
    with ThreadPoolExecutor(workers) as ex:
        arr = np.stack(list(ex.map(lambda p: _load_one(p, size), paths)))
    log(f"loaded {len(arr)} images at {size}x{size} in {time.time() - t:.0f}s ({arr.nbytes / 1e9:.1f} GB)")
    return arr


def final_guard(out_dir, final, allow_repeat):
    marker = Path(out_dir) / "FINAL_DONE"
    if final and marker.exists() and not allow_repeat:
        sys.exit(f"{marker} exists: the test set was already evaluated for this run folder. Use a new --out folder "
                 f"(or --allow-repeat if you really mean it). The protocol is one test evaluation per final configuration.")
    return marker


def log_softmax(x):
    x = np.asarray(x, dtype=np.float64)
    x = x - x.max(1, keepdims=True)
    return x - np.log(np.exp(x).sum(1, keepdims=True))


def report(out_dir, lp_by_role, rows_by_role, tag, extra=None):
    """lp_by_role: role -> (n,3) log-probabilities. Writes preds_<role>.csv, metrics.csv, results.md, bias.json."""
    out_dir = Path(out_dir)
    hold = rows_by_role["holdout_val"]
    bias = M.fit_class_bias(lp_by_role["holdout_val"], hold.crowd_density.values)   # fitted on holdout_val only
    records = []
    for role, lp in lp_by_role.items():
        df = rows_by_role[role]
        raw = np.asarray(lp).argmax(1)
        cor = M.apply_class_bias(lp, bias)
        pd.DataFrame({"id": df.id, "role": role, "label": df.crowd_density, "total_count": df.total_count,
                      "logp_low": lp[:, 0], "logp_medium": lp[:, 1], "logp_high": lp[:, 2],
                      "pred": raw, "pred_corrected": cor}).to_csv(out_dir / f"preds_{role}.csv", index=False)
        for variant, pred in (("raw", raw), ("prior-corrected", cor)):
            r = M.evaluate(df.crowd_density.values, pred)
            lo, hi = M.bootstrap_ci(df.crowd_density.values, pred)
            records.append({"run": tag, "role": role, "variant": variant, "n": r["n"], "accuracy": round(r["accuracy"], 2),
                            "ci95_low": round(lo, 1), "ci95_high": round(hi, 1), "f1_macro": round(r["f1_macro"], 2),
                            "f1_weighted": round(r["f1_w"], 2), "balanced_acc": round(r["balanced_accuracy"], 2),
                            "recall_low": round(r["recall_Low"], 1), "recall_medium": round(r["recall_Medium"], 1),
                            "recall_high": round(r["recall_High"], 1), "pct_predicted_high": round(r["predicted_High_pct"], 1)})
    res = pd.DataFrame(records)
    res.to_csv(out_dir / "metrics.csv", index=False)
    (out_dir / "bias.json").write_text(json.dumps({"class_bias_low_medium_high": [float(b) for b in bias], "fitted_on": "holdout_val"}))
    md = [f"# {tag}", "", f"Prior correction offsets (Low, Medium, High) fitted on holdout_val: {np.round(bias, 2).tolist()}", ""]
    if extra:
        md += [f"- {k}: {v}" for k, v in extra.items()] + [""]
    t = res.drop(columns=["run"])
    md += ["| " + " | ".join(t.columns) + " |", "|" + "---|" * len(t.columns)]
    md += ["| " + " | ".join(str(v) for v in row) + " |" for row in t.itertuples(index=False)]
    (out_dir / "results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    log("\n" + res.drop(columns=["run"]).to_string(index=False))
    return res
