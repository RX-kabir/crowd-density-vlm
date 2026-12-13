"""Put the re-run answers into the models' Experiment B result CSVs, and the uncapped counts into the
YOLO files.

The first YOLO run was cut at 300 boxes per image (max_det). The original files are read from the git
commit below, so running this twice gives the same result. For every image whose count changed, the row's
YOLO count and answer are replaced by the re-run ones; all other rows stay as they were.

All seven models were re-run: the open ones first, then Claude Haiku 5.5 and Claude Sonnet 5.5
(YOLO_cap_rerun_Claude.ipynb) and GPT-6.1 Terra (YOLO_cap_rerun_GPT.ipynb).

Token counts and stop status of replaced Gemma 4 rows are left blank (the re-run did not record them); the
Claude and GPT re-runs recorded them, so they are replaced too.

Usage:  python scripts/yolo_cap_rerun/apply_rerun.py
"""
import io
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE_COMMIT = "098e4ee"  # last commit with the capped-at-300 results

FOLDER = {"5shot": "Five_Shot", "zeroshot": "Zero_Shot", "densitydef": "Zero_Shot_Density"}
SUFFIX = {"5shot": "", "zeroshot": "_zeroshot", "densitydef": "_zeroshot_densitydef"}
CLAUDE = ("haiku", "sonnet")
RECORDS_USAGE = CLAUDE + ("gpt",)


def original_bytes(rel):
    return subprocess.run(["git", "show", f"{BASE_COMMIT}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout


def original(rel, **kwargs):
    """A CSV as it was before the re-run."""
    return pd.read_csv(io.BytesIO(original_bytes(rel)), **kwargs)


def result_folder(model, cond):
    folder = FOLDER[cond]
    if cond == "zeroshot" and model == "llava":
        folder = "Zero_shot"
    if model in CLAUDE:
        return f"claude_{model}/{folder}"
    return f"{model}/{folder}"


def conditions():
    """(model, condition, '' or '_cot', re-run answers file) for every re-run condition."""
    for path in sorted((HERE / "rerun_answers").glob("*_*.csv")):
        parts = path.stem.split("_")
        yield parts[0], parts[1], "_cot" if len(parts) > 2 else "", path


def result_files(model, cond, cot):
    base = f"{result_folder(model, cond)}/{model}_experiment_B{SUFFIX[cond]}{cot}"
    raw = f"{base}.csv"
    if model == "qwen" and cond == "5shot":
        raw = f"{result_folder(model, cond)}/qwen_experiment_B (2).csv"
    return f"{base}_evaluated.csv", raw


def merge(rel, rerun, keep_usage=False):
    """keep_usage: the re-run recorded stop status and token counts (Claude, GPT)."""
    df = original(rel)
    dtypes = df.dtypes
    changed = rerun[~rerun.is_control].set_index("test_filename")
    out = df.set_index("test_filename")
    rows = changed.index
    assert rows.isin(out.index).all(), rel
    for col in ("yolo_predicted_count", "predicted_count", "predicted_density", "raw_response",
                "thinking", "reasoning_forced", "reason_tok") + (
                ("status", "incomplete", "error", "in_tok", "out_tok") if keep_usage else ()):
        if col in out.columns and col in changed.columns:
            values = changed[col]
            if col == "thinking":
                out[col] = out[col].astype(object)
            elif values.dtype.kind == "f" and out[col].dtype.kind == "i":
                out[col] = out[col].astype("Int64")  # keep whole numbers, allow a blank answer
                values = values.astype("Int64")
            out.loc[rows, col] = values
    for col in () if keep_usage else ("in_tok", "out_tok"):
        if col in out.columns:
            out[col] = out[col].astype("Int64")
            out.loc[rows, col] = pd.NA
    if "status" in out.columns and not keep_usage:
        out["status"] = out["status"].astype(object)
        out.loc[rows, "status"] = None
    out = out.reset_index()[list(df.columns)]
    for col in out.columns:  # an all-float column must stay float so untouched rows keep their text
        if dtypes[col].kind == "f" and out[col].dtype.kind != "f":
            out[col] = out[col].astype(float)
    return out


def main():
    for model, cond, cot, path in conditions():
        rerun = pd.read_csv(path)
        for rel in result_files(model, cond, cot):
            header = original_bytes(rel).split(b"\n", 1)[0]     # keep each file's own row ending
            merge(rel, rerun, keep_usage=model in RECORDS_USAGE).to_csv(
                ROOT / rel, index=False, lineterminator="\r\n" if header.endswith(b"\r") else "\n")
        print(f"{model:7s} {cond + cot:15s} {int((~rerun.is_control).sum()):4d} rows replaced")

    # YOLO files: keep the capped counts under their own name, make the uncapped ones the main file
    capped = original_bytes("yolo/yolo_predictions.csv")
    (ROOT / "yolo" / "yolo_predictions_capped300.csv").write_bytes(capped)
    uncapped_path = ROOT / "yolo" / "yolo_predictions_uncapped.csv"
    main_path = ROOT / "yolo" / "yolo_predictions.csv"
    if uncapped_path.exists():
        main_path.write_bytes(uncapped_path.read_bytes())
        uncapped_path.unlink()
    new = pd.read_csv(main_path, dtype={"image_id": str})
    counts = dict(zip(new.image_id.astype(int), new.predicted_count))

    ev = original("yolo/yolo_evaluation.csv", dtype={"image_id": str})
    ev["predicted_count"] = ev.image_id.astype(int).map(counts)
    ev["error"] = ev.predicted_count - ev.ground_truth
    ev["absolute_error"] = ev.error.abs()
    ev.to_csv(ROOT / "yolo" / "yolo_evaluation.csv", index=False, lineterminator="\r\n")

    labels = original("data/test_labels.csv", dtype=str)
    labels["yolo_predicted_count"] = labels.test_filename.astype(int).map(counts)
    labels.to_csv(ROOT / "data" / "test_labels.csv", index=False, lineterminator="\r\n")
    print("YOLO files updated")


if __name__ == "__main__":
    sys.exit(main())
