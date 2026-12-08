"""Shared evaluation for every fine-tuning run (Phase 1, step 3). Density only: labels 0 Low, 1 Medium, 2 High.

Functions
  evaluate(y_true, y_pred)             accuracy, weighted P/R/F1 (as in the earlier model tables), macro-F1, per-class recall
  bootstrap_ci(y_true, y_pred, n)      95% interval of the accuracy (resampling images)
  mcnemar_exact(y_true, pred_a, pred_b)  paired exact test of two classifiers on the same images
  vs_always_high(y_true, y_pred)       exact binomial test of the accuracy against always answering "High"
  fit_class_bias(log_probs, y_true)    prior correction: per-class additive offsets, fitted on the validation set only
  apply_class_bias(log_probs, bias)
  confusion(y_true, y_pred)            3x3 matrix, rows = truth

Rows whose prediction could not be parsed (NaN / -1) count as wrong in accuracy (nothing is dropped silently);
`evaluate` reports how many there were. Weighted P/R/F1 are computed on the parseable rows, as in scripts/summarize_results.py.
"""
import numpy as np
from scipy.stats import binom, binomtest
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

CLASSES = (0, 1, 2)
NAMES = ("Low", "Medium", "High")


def _arr(y_true, y_pred):
    t = np.asarray(y_true, dtype=float)
    p = np.asarray(y_pred, dtype=float)
    p = np.where(np.isin(p, CLASSES), p, np.nan)
    return t.astype(int), p


def evaluate(y_true, y_pred):
    t, p = _arr(y_true, y_pred)
    ok = ~np.isnan(p)
    correct = (p == t)
    out = {"n": len(t), "unparsed": int((~ok).sum()), "accuracy": 100 * correct.mean()}
    tv, pv = t[ok], p[ok].astype(int)
    out["precision_w"] = 100 * precision_score(tv, pv, average="weighted", zero_division=0)
    out["recall_w"] = 100 * recall_score(tv, pv, average="weighted", zero_division=0)
    out["f1_w"] = 100 * f1_score(tv, pv, average="weighted", zero_division=0)
    out["f1_macro"] = 100 * f1_score(tv, pv, average="macro", labels=list(CLASSES), zero_division=0)
    for k, nme in zip(CLASSES, NAMES):
        m = t == k
        out[f"recall_{nme}"] = 100 * correct[m].mean() if m.any() else np.nan
        out[f"predicted_{nme}_pct"] = 100 * (p == k).mean()
    out["balanced_accuracy"] = np.nanmean([out[f"recall_{n}"] for n in NAMES])
    return out


def confusion(y_true, y_pred):
    t, p = _arr(y_true, y_pred)
    ok = ~np.isnan(p)
    return confusion_matrix(t[ok], p[ok].astype(int), labels=list(CLASSES))


def bootstrap_ci(y_true, y_pred, n=2000, seed=0, metric="accuracy"):
    t, p = _arr(y_true, y_pred)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(t), size=(n, len(t)))
    c = (p == t).astype(float)
    if metric == "accuracy":
        vals = 100 * c[idx].mean(axis=1)
    elif metric == "balanced_accuracy":
        vals = np.array([100 * np.mean([c[i][t[i] == k].mean() for k in CLASSES if (t[i] == k).any()]) for i in idx])
    else:
        raise ValueError(metric)
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def mcnemar_exact(y_true, pred_a, pred_b):
    """Exact two-sided McNemar on the discordant pairs. Returns (only_a_right, only_b_right, p_value)."""
    t, a = _arr(y_true, pred_a)
    _, b = _arr(y_true, pred_b)
    ra, rb = (a == t), (b == t)
    n_a, n_b = int((ra & ~rb).sum()), int((~ra & rb).sum())
    n = n_a + n_b
    p = 1.0 if n == 0 else min(1.0, 2 * binom.cdf(min(n_a, n_b), n, 0.5))
    return n_a, n_b, float(p)


def vs_always_high(y_true, y_pred):
    """Exact one-sided binomial: is the accuracy above what answering 'High' for every image gets?"""
    t, p = _arr(y_true, y_pred)
    base = float((t == 2).mean())
    k = int((p == t).sum())
    return base * 100, float(binomtest(k, len(t), base, alternative="greater").pvalue)


def fit_class_bias(log_probs, y_true, grid=np.linspace(-3, 3, 61), objective="balanced_accuracy"):
    """Per-class additive offsets on the log-probabilities (prior correction). Coordinate search, validation data only."""
    lp = np.asarray(log_probs, dtype=float)
    t = np.asarray(y_true, dtype=int)

    def score(b):
        pred = (lp + b).argmax(1)
        rec = [(pred[t == k] == k).mean() for k in CLASSES if (t == k).any()]
        return np.mean(rec) if objective == "balanced_accuracy" else (pred == t).mean()

    bias = np.zeros(3)
    best = score(bias)
    for _ in range(3):
        for k in (0, 1):                  # class 2 (High) is the reference
            for g in grid:
                b = bias.copy(); b[k] = g
                s = score(b)
                if s > best + 1e-12:
                    best, bias = s, b
    return bias


def apply_class_bias(log_probs, bias):
    return (np.asarray(log_probs, dtype=float) + np.asarray(bias)).argmax(1)
