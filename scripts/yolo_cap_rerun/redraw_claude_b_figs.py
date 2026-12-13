"""Redraw the Claude Haiku 5.5 and Sonnet 5.5 Experiment B and A-vs-B figures.

The Claude figures use the GPT figure scripts (scripts/gpt_analysis) with the model name, colours, axis
limits and subtitles swapped; this applies the same swaps and draws from the CSVs.

Usage:  python scripts/yolo_cap_rerun/redraw_claude_b_figs.py                 (current CSVs, into claude_*/)
        python scripts/yolo_cap_rerun/redraw_claude_b_figs.py --old OUT_DIR   (capped-count CSVs, into OUT_DIR)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE_COMMIT = "098e4ee"  # last commit with the capped-at-300 results
FOLDERS = {"": "Five_Shot", "_zeroshot": "Zero_Shot", "_zeroshot_densitydef": "Zero_Shot_Density"}
MODELS = {"haiku": ("Claude Haiku 5.5", "#17A589"), "sonnet": ("Claude Sonnet 5.5", "#C2185B")}


def load_csvs(model, old, tmp):
    """Copy the evaluated A and B CSVs into tmp and return them."""
    frames = {}
    for suffix, folder in FOLDERS.items():
        for exp in ("A", "B"):
            name = f"{model}_experiment_{exp}{suffix}_evaluated.csv"
            rel = f"claude_{model}/{folder}/{name}"
            if old:
                data = subprocess.run(["git", "show", f"{BASE_COMMIT}:{rel}"], cwd=ROOT, check=True,
                                      capture_output=True).stdout
            else:
                data = (ROOT / rel).read_bytes()
            (tmp / name).write_bytes(data)
            frames[exp + suffix] = pd.read_csv(tmp / name)
    return frames


def share_above(df):
    v = df.dropna(subset=["predicted_count"])
    return round(100 * (v.predicted_count >= v.yolo_predicted_count).mean())


def replace(source, pairs):
    for old, new in pairs:
        assert old in source, old
        source = source.replace(old, new)
    return source


def cut(source, marker):
    """Drop the CSV-copy code at the end of a GPT script."""
    return source[:source.index(marker)] if marker in source else source


def scripts_for(model, frames, tmp, out_root):
    name, colour = MODELS[model]
    haiku = model == "haiku"

    def read(script):
        return (ROOT / "scripts" / "gpt_analysis" / script).read_text(encoding="utf-8").replace("\r\n", "\n")

    def paths(s, folder):
        out = out_root / f"claude_{model}" / folder
        out.mkdir(parents=True, exist_ok=True)
        start = s.index("OUT = ")
        line = s[start:s.index("\n", start)]
        return replace(s, [('SRC = "D:/Downloads"', f'SRC = "{tmp.as_posix()}"'), (line, f'OUT = "{out.as_posix()}"')])

    # 5-shot B and A vs B
    s = paths(cut(read("make_fsB_figs.py"), 'for f in ["gpt_experiment_B.csv"'), "Five_Shot")
    above = "most answers are" if haiku else f"{share_above(frames['B'])}% of answers are"
    s = replace(s, [
        ('GPT_A, GPT_B = "#2E75B6", "#E67E22"', f'GPT_A, GPT_B = "{colour}", "#E67E22"'),
        ('MODEL = "GPT-6.1 Terra"', f'MODEL = "{name}"'),
        ("gpt_experiment_", f"{model}_experiment_"), ("gptB_fig", f"{model}B_fig"), ("gptAB_fig", f"{model}AB_fig"),
        ("lim = [0.5, 3e4]", "lim = [0.5, 1e5]" if haiku else "lim = [0.5, 3e4]"),
        ("GPT predicted count", "Claude predicted count"),
        ("(almost every answer is at or above the YOLO count)", f"({above} at or above the YOLO count)"),
    ])
    if not haiku:
        s = replace(s, [('(axes[0], A, "Blues"', '(axes[0], A, "RdPu"'),
                        ("(A over-counts dense scenes; B swings to under-counting; YOLO under-counts most)",
                         "(B removes A's mid-size over-count; both under-count the largest crowds; YOLO under-counts most)")])
    yield "fsB", s

    def common(script, folder, marker):
        s = paths(cut(read(script), marker), folder)
        s = s.replace("gpt_experiment", f"{model}_experiment").replace("GPT-6.1 Terra", name)
        return s.replace("GPT predicted", "Claude predicted").replace("—", "-")

    # zero-shot B
    s = common("make_zsB_figs.py", "Zero_Shot", "\x00")
    s = replace(s, [
        ("gptZSB_fig", f"{model}ZSB_fig"),
        ('GPT = "#2E75B6"', f'GPT = "#E67E22"; TEAL = "{colour}"'),
        ('color="#E67E22", edgecolors="none", label=f"Exact echo', f'color="{colour}", edgecolors="none", label=f"Exact echo'),
        ('color=GPT, edgecolors="none", label=f"Independent', 'color="#E67E22", edgecolors="none", label=f"Independent'),
        ('cmap="Blues"', 'cmap="Oranges"'), ("lim = [0.5, 3e4]", "lim = [0.5, 1e5]"),
        ("(almost every answer is at or above the YOLO count)",
         f"({share_above(frames['B_zeroshot'])}% of answers are at or above the YOLO count)"),
    ])
    yield "zsB", s

    # zero-shot A vs B
    s = common("make_zsAB_figs.py", "Zero_Shot", 'for f in ["gpt_experiment_B_zeroshot.csv"')
    bias = ("(A over-counts increasingly; YOLO under-counts; B's mean bias is near zero at every size)" if haiku
            else "(A over-counts increasingly; YOLO under-counts; B lands near zero up to 500 people)")
    s = replace(s, [
        ("gptZS_AB_fig", f"{model}ZS_AB_fig"),
        ('GPT_A, GPT_B = "#2E75B6", "#E67E22"', f'GPT_A, GPT_B = "{colour}", "#E67E22"'),
        ('"Blues"', '"Greens"' if haiku else '"RdPu"'), ("lim = [0.5, 3e4]", "lim = [0.5, 1e5]"),
        ("(A over-counts increasingly; YOLO under-counts; B lands near zero)", bias),
        ('ax.set_yscale("symlog", linthresh=100)',
         'ax.set_yscale("symlog", linthresh=100); ax.set_ylim(-4000, 12000)'),
    ])
    yield "zsAB", s

    # density-definition B
    s = common("make_ddB_figs.py", "Zero_Shot_Density", 'for f in ["gpt_experiment_B_zeroshot_densitydef.csv"')
    s = replace(s, [
        ("gptDDB_fig", f"{model}DDB_fig"),
        ('GPT_B = "#E67E22"; GPT = "#2E75B6"', f'GPT_B = "#E67E22"; GPT = "{colour}"'),
        ("lim = [0.5, 3e4]", "lim = [0.5, 1e5]"),
        ("(almost every answer is at or above the YOLO count)",
         f"({share_above(frames['B_zeroshot_densitydef'])}% of answers are at or above the YOLO count)"),
    ])
    yield "ddB", s


def main():
    old = "--old" in sys.argv
    out_root = Path(sys.argv[sys.argv.index("--old") + 1]).resolve() if old else ROOT
    for model in MODELS:
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            frames = load_csvs(model, old, tmp)
            for kind, source in scripts_for(model, frames, tmp, out_root):
                script = tmp / f"make_{model}_{kind}.py"
                script.write_text(source, encoding="utf-8")
                subprocess.run([sys.executable, str(script)], check=True, stdout=subprocess.DEVNULL)
                print("drawn", model, kind)


if __name__ == "__main__":
    main()
