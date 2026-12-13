"""Gemma 4 12B: rerun Experiment B (with YOLO count) for the images whose count was cut at 300.

Run on a RunPod pod (PyTorch template, A100):   python -u rerun_gemma4.py
The prompt, inference and data code is taken unchanged from gemma4_runpod/*ExperimentB*.ipynb.
Direct answers are greedy. Chain of thought is sampled (same per-image first-pass seed as the original run),
so its check images show how much answers vary between runs rather than whether the setup is identical.
Results: /workspace/yolo_cap_rerun/
"""
import base64, gzip, json, os, sys

D = json.loads(gzip.decompress(base64.b64decode(
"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"
)))
BASE = os.environ.get("RERUN_BASE", "/workspace")
RESULT_DIR = f"{BASE}/yolo_cap_rerun"
os.makedirs(RESULT_DIR, exist_ok=True)
INT = lambda d: {int(k): v for k, v in d.items()}
NEW, OLD = INT(D["new_yolo"]), INT(D["old_yolo"])


def code(cond, name):
    return D["cells"][cond][name].replace("/workspace", BASE)


def main():
    exec(code("5shot", "download"), {})
    if not os.environ.get("RERUN_SKIP_INSTALL"):
        exec(code("5shot", "install").replace("os.kill(os.getpid(), 9)",
                                              "os.execv(sys.executable, [sys.executable, '-u'] + sys.argv)"), {})

    shared = {"THINKING": True}
    exec(code("5shot", "load"), shared)          # loads the model once (up to 6 images per request)
    summary = {}

    for cond in ("zeroshot", "densitydef", "5shot"):
        ns = dict(shared)
        for name in ("helpers", "prompt", "inference", "data"):
            exec(code(cond, name), ns)
        assert sorted(ns["TEST_FILES"]) == D["cot_subset"], "chain-of-thought subset differs from the original run"
        assert all(ns["YOLO"][f] == OLD[f] for f in OLD), "the pod's yolo_predictions.csv is not the original one"
        ns["YOLO"].update(NEW)

        seed_of = {f: ns["SEED"] + int(ns["TEST_FILES"][p - p % 128]) + p % 128
                   for p, f in enumerate(ns["TEST_FILES"])}
        original_sampling = ns["_sampling"]
        seeds = []

        def sampling(think, n, max_tokens, seed, stops, ns=ns, seeds=seeds, original=original_sampling):
            if think and not ns["GREEDY"] and max_tokens == ns["BUDGET_TOKENS"] and len(seeds) == n:
                kw = dict(max_tokens=max_tokens, stop_token_ids=stops, skip_special_tokens=False)
                return [ns["SamplingParams"](temperature=1.0, top_p=0.95, top_k=64, seed=s, **kw) for s in seeds]
            return original(think, n, max_tokens, seed, stops)

        ns["_sampling"] = sampling

        for mode in ("", "_cot"):
            key = cond + mode
            think = bool(mode)
            ns["THINKING"], ns["MAX_NEW_TOKENS"] = think, 6144 if think else 64
            check = D["cot_controls" if think else "controls"]
            todo = D["cot_changed" if think else "changed"]
            files = check + todo
            if think:
                files = [f for f in ns["TEST_FILES"] if f in set(files)]
            seeds[:] = [seed_of[f] for f in files] if think else []
            print(f"\n=== {key}: {len(todo)} changed + {len(check)} check images ===", flush=True)
            outs = ns["run_safe"]([ns["make_request"](f) for f in files], thinking=think, seed=ns["SEED"])
            orig = INT(D["orig"][key])
            rows = []
            for f, (msg, err) in zip(files, outs):
                r = ns["row_from_message"](f, msg, err)
                r.update(yolo_predicted_count=NEW[f], is_control=f in check,
                         same_as_before=[r["predicted_count"], r["predicted_density"]] == orig[f])
                rows.append(r)
            import pandas as pd
            df = pd.DataFrame(rows)
            cols = ["test_filename", "yolo_predicted_count", "predicted_count", "predicted_density", "raw_response",
                    "is_control", "same_as_before"] + (["reasoning_forced", "reason_tok", "thinking"] if think else [])
            df[cols].to_csv(f"{RESULT_DIR}/gemma4_{key}.csv", index=False)
            summary[key] = dict(check_match=int(df[df.is_control].same_as_before.sum()), check_total=len(check),
                                changed_done=int((~df.is_control).sum()), errors=int(df.error.notna().sum()),
                                unparsed=int(df.predicted_count.isna().sum()))
            print(key, summary[key], flush=True)
            json.dump(summary, open(f"{RESULT_DIR}/summary_gemma4.json", "w"), indent=1)

    print(json.dumps(summary, indent=1))
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
