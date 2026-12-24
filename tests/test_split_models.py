import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import average_precision_score

from nrdphish.experiments import reassign_benign_time, time_split
from nrdphish.features import lexical_frame
from nrdphish.models import CategoryEncoder, CharNgramModel, LGBMModel, LogRegModel


def toy(n=600, seed=0):
    rng = np.random.default_rng(seed)
    words = ["shop", "news", "blog", "cloud", "store", "media", "tech", "travel"]
    rows = []
    for i in range(n):
        y = int(i % 4 == 0)
        if y:
            d = f"paypal-{rng.choice(['login', 'verify', 'secure'])}{rng.integers(100, 999)}.{rng.choice(['top', 'sbs', 'cfd'])}"
        else:
            d = f"{rng.choice(words)}{rng.choice(words)}{i}.{rng.choice(['com', 'net', 'org'])}"
        rows.append({"domain": d, "label": y,
                     "obs_time": pd.Timestamp("2025-01-01", tz="UTC") + pd.Timedelta(days=int(rng.integers(0, 600)))})
    df = pd.DataFrame(rows).drop_duplicates("domain").reset_index(drop=True)
    return pd.concat([df, lexical_frame(df.domain, ["paypal", "google"])], axis=1)


FEATS = lambda D: [c for c in D.columns if c not in ("domain", "label", "obs_time")]  # noqa: E731


def test_time_split_no_overlap_and_ordered():
    D = toy()
    core, val, train, test = time_split(D, 0.3)
    assert train.obs_time.max() <= test.obs_time.min()
    assert core.obs_time.max() <= val.obs_time.min()
    assert set(train.domain).isdisjoint(test.domain)
    assert len(train) + len(test) == len(D)


def test_reassign_benign_time_keeps_positives_and_is_reproducible():
    D = toy()
    R = reassign_benign_time(D, 7)
    a = D[D.label == 1].set_index("domain").obs_time.sort_index()
    b = R[R.label == 1].set_index("domain").obs_time.sort_index()
    assert (a == b).all()
    assert R.obs_time.is_monotonic_increasing
    assert (reassign_benign_time(D, 7).domain.values == R.domain.values).all()


def test_reassign_benign_time_respects_creation_date():
    D = toy()
    D["created_ts"] = pd.Series(pd.NaT, index=D.index, dtype="datetime64[ns, UTC]")
    m = D.label == 0
    # một nửa benign được tạo giữa giai đoạn -> không được quan sát trước ngày tạo
    D.loc[m, "created_ts"] = pd.Timestamp("2025-10-01", tz="UTC")
    D["age_days"] = np.nan
    R = reassign_benign_time(D, 3)
    b = R[R.label == 0]
    assert (b.obs_time >= b.created_ts).all()
    assert (b.age_days >= 0).all()


def test_category_encoder_unseen_maps_other():
    tr = pd.DataFrame({"tld": ["com"] * 10 + ["top"] * 2})
    enc = CategoryEncoder(["tld"], min_count=5).fit(tr)
    out = enc.transform(pd.DataFrame({"tld": ["com", "top", "zzz", None]}))
    assert list(out.tld.astype(str)) == ["com", "__other__", "__other__", "__other__"]


@pytest.mark.parametrize("cls", ["lgbm", "lr", "char"])
def test_models_learn_toy(cls):
    D = toy()
    params = {"n_estimators": 50, "learning_rate": 0.1, "num_leaves": 7, "min_child_samples": 5}
    m = {"lgbm": LGBMModel(FEATS(D), params, 0), "lr": LogRegModel(FEATS(D), {"C": 1.0}, 0),
         "char": CharNgramModel({"C": 1.0}, 0)}[cls]
    _, _, train, test = time_split(D, 0.3)
    m.fit(train, train.label.values)
    s = m.predict_proba(test)
    assert s.shape == (len(test),) and np.all((s >= 0) & (s <= 1))
    assert average_precision_score(test.label, s) > 0.9


def test_lgbm_deterministic_with_seed():
    D = toy()
    p = {"n_estimators": 30, "subsample": 0.8, "subsample_freq": 1, "colsample_bytree": 0.8}
    a = LGBMModel(FEATS(D), p, 3).fit(D, D.label.values).predict_proba(D)
    b = LGBMModel(FEATS(D), p, 3).fit(D, D.label.values).predict_proba(D)
    assert np.allclose(a, b)
