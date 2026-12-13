"""Redraw the GPT-6.1 Terra Experiment B and A-vs-B figures with the scripts in scripts/gpt_analysis.

Those scripts read CSVs from a download folder and copy them next to the figures; here they read the CSVs of
the repository and only draw.

Usage:  python scripts/yolo_cap_rerun/redraw_gpt_b_figs.py                 (current CSVs, into gpt/)
        python scripts/yolo_cap_rerun/redraw_gpt_b_figs.py --old OUT_DIR   (capped-count CSVs, into OUT_DIR)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE_COMMIT = "098e4ee"  # last commit with the capped-at-300 results
FOLDERS = {"": "Five_Shot", "_zeroshot": "Zero_Shot", "_zeroshot_densitydef": "Zero_Shot_Density"}
# script -> (folder, where its trailing CSV-copy code starts)
SCRIPTS = {"make_fsB_figs.py": ("Five_Shot", 'for f in ["gpt_experiment_B.csv"'),
           "make_zsB_figs.py": ("Zero_Shot", None),
           "make_zsAB_figs.py": ("Zero_Shot", 'for f in ["gpt_experiment_B_zeroshot.csv"'),
           "make_ddB_figs.py": ("Zero_Shot_Density", 'for f in ["gpt_experiment_B_zeroshot_densitydef.csv"')}


def load_csvs(old, tmp):
    """Copy the evaluated A and B CSVs into tmp."""
    for suffix, folder in FOLDERS.items():
        for exp in ("A", "B"):
            name = f"gpt_experiment_{exp}{suffix}_evaluated.csv"
            rel = f"gpt/{folder}/{name}"
            if old:
                data = subprocess.run(["git", "show", f"{BASE_COMMIT}:{rel}"], cwd=ROOT, check=True,
                                      capture_output=True).stdout
            else:
                data = (ROOT / rel).read_bytes()
            (tmp / name).write_bytes(data)


def adapted(script, folder, marker, tmp, out_root, old):
    s = (ROOT / "scripts" / "gpt_analysis" / script).read_text(encoding="utf-8").replace("\r\n", "\n")
    if marker and marker in s:
        s = s[:s.index(marker)]
    out = out_root / "gpt" / folder
    out.mkdir(parents=True, exist_ok=True)
    start = s.index("OUT = ")
    line = s[start:s.index("\n", start)]
    assert 'SRC = "D:/Downloads"' in s
    # with the uncapped counts, zero-shot B is near zero only up to 1,000 people
    if script == "make_zsAB_figs.py" and not old:
        assert "B lands near zero)" in s
        s = s.replace("B lands near zero)", "B lands near zero up to 1,000 people)")
    return s.replace('SRC = "D:/Downloads"', f'SRC = "{tmp.as_posix()}"').replace(line, f'OUT = "{out.as_posix()}"')


def main():
    old = "--old" in sys.argv
    out_root = Path(sys.argv[sys.argv.index("--old") + 1]).resolve() if old else ROOT
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        load_csvs(old, tmp)
        for script, (folder, marker) in SCRIPTS.items():
            path = tmp / script
            path.write_text(adapted(script, folder, marker, tmp, out_root, old), encoding="utf-8")
            subprocess.run([sys.executable, str(path)], check=True, stdout=subprocess.DEVNULL)
            print("drawn", script)


if __name__ == "__main__":
    main()
