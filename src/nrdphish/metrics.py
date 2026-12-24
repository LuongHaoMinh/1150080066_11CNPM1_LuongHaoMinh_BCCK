"""Các metric: PR-AUC, ROC-AUC, recall tại FPR thấp, bootstrap CI, PSI (drift)."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, roc_curve


def recall_at_fpr(y: np.ndarray, s: np.ndarray, fpr_target: float) -> float:
    """TPR lớn nhất đạt được khi FPR <= fpr_target (nội suy bậc thang, bảo thủ)."""
    y = np.asarray(y)
    if y.min() == y.max():
        return float("nan")
    fpr, tpr, _ = roc_curve(y, s)
    ok = fpr <= fpr_target + 1e-12
    return float(tpr[ok].max()) if ok.any() else 0.0


def threshold_at_fpr(y: np.ndarray, s: np.ndarray, fpr_target: float) -> float:
    """Ngưỡng nhỏ nhất sao cho FPR trên tập (validation) <= fpr_target."""
    neg = np.sort(np.asarray(s)[np.asarray(y) == 0])[::-1]
    k = int(np.floor(fpr_target * len(neg)))
    if len(neg) == 0:
        return 0.5
    return float(neg[k]) + 1e-12 if k < len(neg) else float(neg[-1])


def all_metrics(y, s, fpr_targets=(0.001, 0.01), threshold: float | None = None) -> dict:
    y, s = np.asarray(y), np.asarray(s)
    out = {
        "n": int(len(y)), "n_pos": int(y.sum()),
        "pr_auc": float(average_precision_score(y, s)) if y.max() > y.min() else float("nan"),
        "roc_auc": float(roc_auc_score(y, s)) if y.max() > y.min() else float("nan"),
        "brier": float(brier_score_loss(y, np.clip(s, 0, 1))),
        "prevalence": float(y.mean()),
    }
    for f in fpr_targets:
        out[f"recall@fpr{f:g}"] = recall_at_fpr(y, s, f)
    if threshold is not None:
        pred = s >= threshold
        tp = int((pred & (y == 1)).sum()); fp = int((pred & (y == 0)).sum())
        fn = int((~pred & (y == 1)).sum()); tn = int((~pred & (y == 0)).sum())
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        out.update({"threshold": float(threshold), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                    "precision": prec, "recall": rec, "fpr": fp / (fp + tn) if fp + tn else 0.0,
                    "f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0})
    return out


def bootstrap_ci(y, s, metric_fn, n_boot: int = 1000, seed: int = 0, alpha: float = 0.05) -> tuple[float, float]:
    """Bootstrap phân tầng theo lớp (giữ nguyên số mẫu dương/âm)."""
    y, s = np.asarray(y), np.asarray(s)
    rng = np.random.default_rng(seed)
    pos, neg = np.where(y == 1)[0], np.where(y == 0)[0]
    vals = []
    for _ in range(n_boot):
        idx = np.concatenate([rng.choice(pos, len(pos)), rng.choice(neg, len(neg))])
        vals.append(metric_fn(y[idx], s[idx]))
    lo, hi = np.nanpercentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)


def psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    """Population Stability Index: < 0.1 ổn định, 0.1-0.25 lệch vừa, > 0.25 lệch mạnh."""
    e = np.asarray(expected, dtype=float); a = np.asarray(actual, dtype=float)
    e, a = e[~np.isnan(e)], a[~np.isnan(a)]
    if len(e) == 0 or len(a) == 0:
        return float("nan")
    vals = np.unique(e)
    if len(vals) <= bins:
        # đặc trưng rời rạc/nhị phân: phân vị trùng nhau sẽ gộp hết vào 1 bin -> dùng phân phối theo giá trị
        keys = np.union1d(vals, np.unique(a))
        pe = np.array([(e == k).mean() for k in keys])
        pa = np.array([(a == k).mean() for k in keys])
        pe, pa = np.clip(pe, 1e-4, None), np.clip(pa, 1e-4, None)
        return float(np.sum((pa - pe) * np.log(pa / pe)))
    qs = np.unique(np.quantile(e, np.linspace(0, 1, bins + 1)))
    if len(qs) < 2:
        return 0.0
    qs[0], qs[-1] = -np.inf, np.inf
    pe = np.histogram(e, qs)[0] / len(e)
    pa = np.histogram(a, qs)[0] / len(a)
    pe, pa = np.clip(pe, 1e-4, None), np.clip(pa, 1e-4, None)
    return float(np.sum((pa - pe) * np.log(pa / pe)))
