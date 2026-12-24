import numpy as np
import pandas as pd

from nrdphish.benchmark import ece, mcnemar, net_benefit, paired_bootstrap, skeleton, tau_acc
from nrdphish.dl_models import CharDLModel, encode


def test_skeleton_groups_campaign_variants():
    assert skeleton("paypal-secure-2291.top") == skeleton("paypalsecure7.sbs") == "paypalsecure#"
    assert skeleton("google.com") != skeleton("goggle.com")


def test_tau_acc_is_accuracy_maximiser():
    y = np.array([0, 0, 0, 1, 1, 1])
    s = np.array([.1, .2, .6, .5, .8, .9])
    t, acc = tau_acc(y, s)
    assert acc == ((s >= t) == y).mean() == 5 / 6


def test_ece_perfect_and_bad():
    y = np.r_[np.zeros(500), np.ones(500)]
    assert ece(y, np.r_[np.zeros(500), np.ones(500)]) < 1e-9
    assert ece(y, np.full(1000, 0.9)) > 0.3


def test_mcnemar_identical_and_different():
    y = np.array([1, 0] * 50)
    assert mcnemar(y, y == 1, y == 1)[2] == 1.0
    a = y == 1
    b = a.copy(); b[:40] = ~b[:40]                 # b sai 40 mẫu mà a đúng
    bb, cc, p = mcnemar(y, a, b)
    assert bb == 40 and cc == 0 and p < 1e-6


def test_paired_bootstrap_sign():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 600)
    good = y + rng.normal(0, .5, 600)
    bad = y + rng.normal(0, 2.0, 600)
    r = paired_bootstrap(y, good, bad, .5, .5, B=200)
    assert r["auroc"]["lo"] > 0 and r["auroc"]["p"] < 0.05


def test_net_benefit_treat_none_is_zero():
    y = np.array([0, 1, 0, 1])
    assert np.allclose(net_benefit(y, np.zeros(4), [0.5]), 0)


def test_char_encode_and_tiny_training():
    X = encode(["paypal-login.top", "a" * 100])
    assert X.shape == (2, 48) and X[0, 0] > 1 and X[1].min() > 0
    doms = [f"secure-login{i}.top" for i in range(60)] + [f"news{i}site.com" for i in range(60)]
    df = pd.DataFrame({"domain": doms})
    y = np.r_[np.ones(60), np.zeros(60)]
    m = CharDLModel("cnn", seed=1, epochs=8).fit(df, y)
    p = m.predict_proba(df)
    assert p.shape == (120,) and (p[:60].mean() > p[60:].mean())
