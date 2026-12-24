import numpy as np
from sklearn.metrics import average_precision_score

from nrdphish.metrics import all_metrics, bootstrap_ci, psi, recall_at_fpr, threshold_at_fpr


def test_recall_at_fpr_perfect():
    y = np.array([0] * 1000 + [1] * 10)
    s = np.r_[np.zeros(1000), np.ones(10)]
    assert recall_at_fpr(y, s, 0.001) == 1.0


def test_recall_at_fpr_known_case():
    # 1000 âm, đúng 1 âm có điểm cao nhất -> FPR<=0.1% cho phép 1 FP
    y = np.array([0] * 1000 + [1] * 4)
    s = np.r_[np.linspace(0, .5, 999), [0.99], [0.95, 0.9, 0.6, 0.4]]
    assert recall_at_fpr(y, s, 0.001) == 0.75
    assert recall_at_fpr(y, s, 0.0) == 0.0


def test_threshold_respects_fpr():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 5000)
    s = rng.random(5000) + y * 0.5
    t = threshold_at_fpr(y, s, 0.01)
    assert ((s >= t) & (y == 0)).sum() / (y == 0).sum() <= 0.01


def test_all_metrics_confusion_consistent():
    y = np.array([0, 0, 1, 1]); s = np.array([.1, .8, .7, .9])
    m = all_metrics(y, s, (0.01,), threshold=0.75)
    assert m["tp"] + m["fn"] == 2 and m["fp"] + m["tn"] == 2 and m["tp"] == 1 and m["fp"] == 1


def test_single_class_returns_nan():
    m = all_metrics(np.zeros(5), np.random.rand(5))
    assert np.isnan(m["pr_auc"]) and np.isnan(m["roc_auc"])


def test_bootstrap_ci_contains_point():
    rng = np.random.default_rng(1)
    y = rng.integers(0, 2, 500); s = rng.random(500) + y
    lo, hi = bootstrap_ci(y, s, average_precision_score, 200, 0)
    assert lo <= average_precision_score(y, s) <= hi


def test_psi():
    rng = np.random.default_rng(2)
    a = rng.normal(0, 1, 5000)
    assert psi(a, rng.normal(0, 1, 5000)) < 0.05
    assert psi(a, rng.normal(1.5, 1, 5000)) > 0.25


def test_psi_binary_feature_detects_shift():
    # đặc trưng nhị phân thưa: trước đây mọi phân vị = 0 -> PSI luôn 0 (lỗi)
    e = np.r_[np.zeros(950), np.ones(50)]
    assert psi(e, e.copy()) < 1e-9
    assert psi(e, np.r_[np.zeros(600), np.ones(400)]) > 0.25
