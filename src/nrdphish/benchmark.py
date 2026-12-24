"""Benchmark công bằng: 11 mô hình, cùng giao thức khoá ngưỡng.

* 4 tập dữ liệu: ours_lexical, ours_enriched (PhishTank+Tranco, chia theo thời gian), phiusiil (UCI/Mendeley,
  chỉ eTLD+1), marques2021 (32 đặc trưng tính sẵn; + biến thể bỏ DNSRecordType).
* 11 mô hình: LR, Linear SVM, Gaussian NB, Decision Tree, Random Forest, HistGradientBoosting, MLP,
  char n-gram LR, char-CNN, char-BiLSTM và LightGBM (mô hình của đề tài).
* Giao thức vận hành: mỗi mô hình fit trên core-train, chọn τ* trên validation (max accuracy; và ngưỡng
  FPR 1%), ĐÓNG BĂNG τ* khi đánh giá test. Không tinh chỉnh riêng cho mô hình của đề tài.
* Thống kê: bootstrap GHÉP CẶP (ΔAUROC, ΔAUPRC, ΔACC@τ* so với LightGBM, p-value), McNemar ở τ*, ECE/Brier,
  Decision Curve Analysis, ổn định theo seed, theo độ dài tên miền, kiểm tra rò rỉ gần-trùng (skeleton) giữa các split.
"""
from __future__ import annotations

import json
import re
import shutil
import time
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import binomtest, chi2  # noqa: E402
from sklearn.compose import ColumnTransformer  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier  # noqa: E402
from sklearn.impute import SimpleImputer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import (average_precision_score, brier_score_loss, precision_recall_curve,  # noqa: E402
                             roc_auc_score, roc_curve)
from sklearn.model_selection import GroupShuffleSplit  # noqa: E402
from sklearn.naive_bayes import GaussianNB  # noqa: E402
from sklearn.neural_network import MLPClassifier  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler  # noqa: E402
from sklearn.svm import LinearSVC  # noqa: E402
from sklearn.tree import DecisionTreeClassifier  # noqa: E402

from .common import ROOT, environment_info, get_logger, registered_domain, set_seed, split_domain, write_json  # noqa: E402
from .features import CATEGORICAL, feature_groups, lexical_frame, load_brands  # noqa: E402
from .metrics import recall_at_fpr, threshold_at_fpr  # noqa: E402
from .models import CharNgramModel, LGBMModel  # noqa: E402

log = get_logger("nrdphish.bench")
OURS = "LightGBM (đề tài)"
TAB_MODELS = ["LR", "LinearSVM", "GaussianNB", "DecisionTree", "RandomForest", "HistGB", "MLP", OURS]
STR_MODELS = ["CharNgram-LR", "CharCNN", "CharBiLSTM"]


# ============================================================================ datasets
def skeleton(domain: str) -> str:
    """'Khung' tên miền để gom gần-trùng theo chiến dịch: bỏ TLD, gộp chuỗi số, bỏ dấu '-'.
    vd: paypal-secure-2291.top, paypal-secure-7.sbs -> 'paypalsecure#'."""
    sld = split_domain(domain)[0] if "." in domain else domain
    return re.sub(r"\d+", "#", sld.lower()).replace("-", "")


def _three_way_group_split(df, groups, seed, test=0.15, val=0.15):
    gss = GroupShuffleSplit(n_splits=1, test_size=test, random_state=seed)
    tr_i, te_i = next(gss.split(df, groups=groups))
    rest, test_df = df.iloc[tr_i], df.iloc[te_i]
    gss2 = GroupShuffleSplit(n_splits=1, test_size=val / (1 - test), random_state=seed + 1)
    c_i, v_i = next(gss2.split(rest, groups=groups.iloc[tr_i]))
    return rest.iloc[c_i], rest.iloc[v_i], test_df


def ours(cfg, seed, kind: str):
    from .experiments import load_tables, reassign_benign_time, time_split
    if not hasattr(ours, "_cache"):
        X_lex, X_en = load_tables(cfg)
        from .enrich import JsonlCache
        rd = JsonlCache(cfg["paths"]["interim"] / "rdap_cache.jsonl").data
        X_en["created_ts"] = pd.to_datetime(X_en["domain"].map(lambda d: (rd.get(d) or {}).get("created")),
                                            utc=True, errors="coerce")
        ours._cache = (X_lex, X_en, feature_groups(X_en.columns))
    X_lex, X_en, groups = ours._cache
    D0 = X_lex if kind == "lexical" else X_en
    D = reassign_benign_time(D0, seed)
    core, val, _, test = time_split(D, cfg["split"]["test_fraction"])
    feats = groups["lex"] if kind == "lexical" else groups["lex"] + groups["rdap"]
    return core, val, test, feats, True


def phiusiil(cfg, seed, n_max=30000):
    p = cfg["paths"]["processed"] / "phiusiil_domains.parquet"
    if not p.exists():
        raw = pd.read_csv(cfg["paths"]["raw"] / "external" / "phiusiil_data.csv", usecols=["URL", "label"])
        raw["domain"] = raw["URL"].map(registered_domain)
        raw = raw.dropna(subset=["domain"])
        raw["label"] = 1 - raw["label"]                       # đảo nhãn: 1 = phishing (thống nhất toàn đề tài)
        g = raw.groupby("domain")["label"].agg(["mean", "size"]).reset_index()
        conflict = g[(g["mean"] > 0) & (g["mean"] < 1)]
        g = g[(g["mean"] == 0) | (g["mean"] == 1)].rename(columns={"mean": "label"})
        g["label"] = g["label"].astype(int)
        stats = {"urls": int(len(raw)), "unique_domains": int(len(g) + len(conflict)),
                 "conflicting_label_domains_dropped": int(len(conflict)),
                 "after_dedup": int(len(g)), "pos": int(g.label.sum())}
        # lấy mẫu phân tầng (giới hạn chi phí CPU cho các mô hình học sâu)
        g = pd.concat([g[g.label == k].sample(n=min(int((g.label == k).sum()), n_max // 2), random_state=cfg["seed"])
                       for k in (0, 1)])
        brands = load_brands(cfg["paths"]["processed"] / "brand_reference.txt")
        g = pd.concat([g.reset_index(drop=True), lexical_frame(g["domain"], brands)], axis=1)
        g["skeleton"] = g["domain"].map(skeleton)
        g.to_parquet(p, index=False)
        write_json(stats | {"sampled": int(len(g))}, cfg["paths"]["results"] / "phiusiil_prep_stats.json")
    D = pd.read_parquet(p)
    core, val, test = _three_way_group_split(D, D["skeleton"], seed)   # cụm gần-trùng không vượt ranh giới split
    feats = [c for c in lexical_frame(["example.com"], []).columns]
    return core, val, test, feats, True


MARQ_CAT = ["TLD", "CountryCode", "RegisteredCountry", "RegisteredOrg", "DNSRecordType"]


def marques(cfg, seed, drop_dnstype=False):
    p = cfg["paths"]["processed"] / "marques_dedup.parquet"
    if not p.exists():
        m = pd.read_csv(cfg["paths"]["raw"] / "external" / "marques_BenignAndMaliciousDataset.csv")
        feat_cols = [c for c in m.columns if c not in ("Domain", "Ip", "Class")]
        n0 = len(m)
        dup = m.duplicated(subset=feat_cols + ["Class"])
        m = m[~dup]
        conflict = m.duplicated(subset=feat_cols, keep=False)          # cùng đặc trưng, khác nhãn
        m = m[~conflict].rename(columns={"Class": "label"})
        for c in MARQ_CAT:
            m[c] = m[c].astype(str)
        for c in m.columns:
            if m[c].dtype == bool:
                m[c] = m[c].astype(int)
        # sau khi khử trùng lặp, mỗi tổ hợp đặc trưng là duy nhất -> nhóm = chỉ số hàng (ổn định, tái lập được)
        m["group"] = np.arange(len(m))
        m.to_parquet(p, index=False)
        write_json({"rows": n0, "exact_duplicates_dropped": int(dup.sum()),
                    "conflicting_rows_dropped": int(conflict.sum()), "after": int(len(m)),
                    "pos": int(m.label.sum())}, cfg["paths"]["results"] / "marques_prep_stats.json")
    D = pd.read_parquet(p)
    for c in MARQ_CAT:                      # LightGBM cần kiểu category; từ vựng chung, không chứa thông tin nhãn
        D[c] = D[c].astype("category")
    core, val, test = _three_way_group_split(D, D["group"], seed)
    feats = [c for c in D.columns if c not in ("Domain", "Ip", "label", "group")]
    if drop_dnstype:
        feats = [c for c in feats if c != "DNSRecordType"]
    return core, val, test, feats, False


DATASETS = {
    "ours_lexical": lambda cfg, s: ours(cfg, s, "lexical"),
    "ours_enriched": lambda cfg, s: ours(cfg, s, "enriched"),
    "phiusiil": lambda cfg, s: phiusiil(cfg, s),
    "marques2021": lambda cfg, s: marques(cfg, s),
    "marques2021_noDNSType": lambda cfg, s: marques(cfg, s, drop_dnstype=True),
}


# ============================================================================ models
class SkModel:
    """Bọc mô hình scikit-learn: tiền xử lý số/phân loại học trên TRAIN, xuất xác suất."""

    def __init__(self, name, feats, seed):
        self.name, self.feats, self.seed = name, feats, seed
        self.cat = [c for c in feats if c in CATEGORICAL or c in MARQ_CAT]
        self.num = [c for c in feats if c not in self.cat]

    def _est(self):
        s = self.seed
        return {"LR": LogisticRegression(max_iter=3000, class_weight="balanced", random_state=s),
                "LinearSVM": LinearSVC(C=0.5, class_weight="balanced", random_state=s, max_iter=5000),
                "GaussianNB": GaussianNB(),
                "DecisionTree": DecisionTreeClassifier(min_samples_leaf=5, class_weight="balanced", random_state=s),
                "RandomForest": RandomForestClassifier(n_estimators=300, min_samples_leaf=2, n_jobs=4,
                                                       class_weight="balanced_subsample", random_state=s),
                "HistGB": HistGradientBoostingClassifier(max_iter=300, learning_rate=0.08, class_weight="balanced",
                                                         random_state=s),
                "MLP": MLPClassifier(hidden_layer_sizes=(64, 32), early_stopping=True, max_iter=200,
                                     random_state=s)}[self.name]

    def fit(self, X, y):
        dense_onehot = self.name in ("LR", "LinearSVM", "GaussianNB", "MLP")
        if dense_onehot:
            cat_t = OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=20, sparse_output=False)
            num_t = Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())])
        else:
            cat_t = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1,
                                   encoded_missing_value=-1)
            num_t = SimpleImputer(strategy="median")
        pre = ColumnTransformer([("num", num_t, self.num), ("cat", cat_t, self.cat)])
        self.pipe = Pipeline([("pre", pre), ("est", self._est())])
        self.pipe.fit(self._prep(X), y)
        return self

    def _prep(self, X):
        X = X[self.feats].copy()
        for c in self.cat:
            col = X[c].astype("object")
            X[c] = col.where(col.notna(), "__none__").astype(str)
        return X

    def predict_proba(self, X):
        Xp = self._prep(X)
        if self.name == "LinearSVM":
            d = self.pipe.decision_function(Xp)
            return 1 / (1 + np.exp(-d))                   # điểm SVM -> (0,1); xếp hạng giữ nguyên
        return self.pipe.predict_proba(Xp)[:, 1]

    @property
    def n_params(self):
        est = self.pipe.named_steps["est"]
        if hasattr(est, "coef_"):
            return int(est.coef_.size + np.size(est.intercept_))
        if hasattr(est, "coefs_"):
            return int(sum(w.size for w in est.coefs_) + sum(b.size for b in est.intercepts_))
        if hasattr(est, "estimators_"):
            return int(sum(t.tree_.node_count for t in est.estimators_))
        if hasattr(est, "tree_"):
            return int(est.tree_.node_count)
        if hasattr(est, "_predictors"):
            return int(sum(p[0].get_n_leaf_nodes() for p in est._predictors))
        if hasattr(est, "theta_"):
            return int(est.theta_.size + est.var_.size)
        return -1


def make_model(name, feats, seed, cfg):
    if name == OURS:
        return LGBMModel(feats, cfg["model"]["lgbm"], seed)
    if name == "CharNgram-LR":
        return CharNgramModel(cfg["model"]["logreg"], seed)
    if name in ("CharCNN", "CharBiLSTM"):
        from .dl_models import CharDLModel
        return CharDLModel("cnn" if name == "CharCNN" else "bilstm", seed)
    return SkModel(name, feats, seed)


def n_params(m):
    if isinstance(m, LGBMModel):
        return int(m.model.booster_.num_trees() * m.model.get_params()["num_leaves"])  # cận trên số lá
    if isinstance(m, CharNgramModel):
        return int(m.pipe.named_steps["lr"].coef_.size)
    return int(getattr(m, "n_params", -1))


# ============================================================================ metrics / stats
def tau_acc(y, s):
    """τ* = ngưỡng tối đa hoá accuracy trên VALIDATION."""
    order = np.argsort(-s)
    ys, ss = y[order], s[order]
    tp = np.cumsum(ys)
    fp = np.cumsum(1 - ys)
    P, N = ys.sum(), len(ys) - ys.sum()
    acc = (tp + (N - fp)) / len(ys)
    k = int(np.argmax(acc))
    return float(ss[k]), float(acc[k])


def ece(y, p, bins=10):
    p = np.clip(p, 0, 1)
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    e = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            e += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(e)


def mcnemar(y, pa, pb):
    """McNemar giữa 2 bộ phân loại trên cùng tập test (exact nếu b+c < 25)."""
    ca, cb = pa == y, pb == y
    b, c = int((ca & ~cb).sum()), int((~ca & cb).sum())
    if b + c == 0:
        return b, c, 1.0
    if b + c < 25:
        return b, c, float(binomtest(b, b + c, 0.5).pvalue)
    stat = (abs(b - c) - 1) ** 2 / (b + c)
    return b, c, float(chi2.sf(stat, 1))


def paired_bootstrap(y, s_ours, s_base, t_ours, t_base, B=1000, seed=0):
    """Bootstrap phân tầng GHÉP CẶP: cùng chỉ số mẫu cho 2 mô hình -> Δ = ours − baseline."""
    rng = np.random.default_rng(seed)
    pos, neg = np.where(y == 1)[0], np.where(y == 0)[0]
    d = {"auroc": [], "auprc": [], "acc": []}
    ao, ab = (s_ours >= t_ours) == y, (s_base >= t_base) == y
    for _ in range(B):
        i = np.concatenate([rng.choice(pos, len(pos)), rng.choice(neg, len(neg))])
        d["auroc"].append(roc_auc_score(y[i], s_ours[i]) - roc_auc_score(y[i], s_base[i]))
        d["auprc"].append(average_precision_score(y[i], s_ours[i]) - average_precision_score(y[i], s_base[i]))
        d["acc"].append(ao[i].mean() - ab[i].mean())
    out = {}
    for k, v in d.items():
        v = np.asarray(v)
        p = 2 * min((v <= 0).mean(), (v >= 0).mean())
        out[k] = {"delta": float(np.mean(v)), "lo": float(np.percentile(v, 2.5)), "hi": float(np.percentile(v, 97.5)),
                  "p": float(max(p, 1 / B))}
    return out


def net_benefit(y, p, thresholds):
    n = len(y)
    out = []
    for t in thresholds:
        pred = p >= t
        tp = (pred & (y == 1)).sum() / n
        fp = (pred & (y == 0)).sum() / n
        out.append(tp - fp * t / (1 - t))
    return np.array(out)


# ============================================================================ main
def run_benchmark(cfg, seeds=None, datasets=None, B=1000):
    seeds = seeds or cfg["seeds"][:3]
    datasets = datasets or list(DATASETS)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = cfg["paths"]["results"] / "benchmark" / f"run_{stamp}"
    (out / "figures").mkdir(parents=True, exist_ok=True)
    flog = get_logger("nrdphish.bench", out / "run.log")
    shutil.copy(ROOT / "configs" / "config.yaml", out / "config.yaml")
    write_json(environment_info(), out / "environment.json")
    rows, keep, leak = [], {}, {}

    for dname in datasets:
        for seed in seeds:
            set_seed(seed)
            core, val, test, feats, has_str = DATASETS[dname](cfg, seed)
            if seed == seeds[0]:
                leak[dname] = leakage_report(core, val, test, has_str)
                flog.info("[%s] core=%d val=%d test=%d (pos test %.3f) | %s", dname, len(core), len(val), len(test),
                          test.label.mean(), leak[dname])
            names = TAB_MODELS + (STR_MODELS if has_str else [])
            # tập test "sạch cụm": loại tên miền có skeleton (mẫu chiến dịch) đã xuất hiện trong train/val
            clean = None
            if "domain" in test.columns and dname.startswith("ours"):
                sk_tr = set(pd.concat([core, val]).domain.map(skeleton))
                clean = ~test.domain.map(skeleton).isin(sk_tr).values
            for name in names:
                t0 = time.time()
                m = make_model(name, feats, seed, cfg)
                if name in ("CharCNN", "CharBiLSTM"):
                    m.fit(core, core.label.values, val, val.label.values)   # early stopping trên validation
                else:
                    m.fit(core, core.label.values)
                tr = time.time() - t0
                sv, st = m.predict_proba(val), m.predict_proba(test)
                yv, yt = val.label.values, test.label.values
                tau, vacc = tau_acc(yv, sv)
                tfpr = threshold_at_fpr(yv, sv, 0.01)
                pred = st >= tau
                r = {"dataset": dname, "model": name, "seed": seed, "n_test": len(yt), "pos_rate": float(yt.mean()),
                     "VAL_ACC*": vacc, "TEST_ACC": float((pred == yt).mean()), "tau*": tau,
                     "AUROC": float(roc_auc_score(yt, st)), "AUPRC": float(average_precision_score(yt, st)),
                     "F1@tau": _f1(yt, pred), "Recall@FPR1%": recall_at_fpr(yt, st, 0.01),
                     "Recall@tauFPR1%(val)": float(((st >= tfpr) & (yt == 1)).sum() / max(yt.sum(), 1)),
                     "FPR@tauFPR1%(val)": float(((st >= tfpr) & (yt == 0)).sum() / max((yt == 0).sum(), 1)),
                     "ECE": ece(yt, st), "Brier": float(brier_score_loss(yt, np.clip(st, 0, 1))),
                     "params": n_params(m), "train_s": tr}
                if clean is not None:
                    r.update({"AUROC_clean": float(roc_auc_score(yt[clean], st[clean])),
                              "AUPRC_clean": float(average_precision_score(yt[clean], st[clean])),
                              "Recall@FPR1%_clean": recall_at_fpr(yt[clean], st[clean], 0.01),
                              "n_test_clean": int(clean.sum()), "pos_rate_clean": float(yt[clean].mean())})
                rows.append(r)
                if seed == seeds[0]:
                    keep[(dname, name)] = {"y": yt, "s": st, "tau": tau, "test": test}
                flog.info("[%s|s%d] %-18s AUROC=%.4f AUPRC=%.4f ACC=%.4f tau*=%.3f (%.1fs)", dname, seed, name,
                          r["AUROC"], r["AUPRC"], r["TEST_ACC"], tau, tr)
        pd.DataFrame(rows).to_csv(out / "results_raw.csv", index=False)     # lưu dần

    raw = pd.DataFrame(rows)
    summ = raw.groupby(["dataset", "model"]).agg(["mean", "std"]).drop(columns=["seed"], level=0, errors="ignore")
    summ.columns = [f"{a}_{b}" for a, b in summ.columns]
    summ = summ.reset_index()
    summ.to_csv(out / "results_summary.csv", index=False)

    stats = statistics(keep, datasets, out, B)
    write_json(stats, out / "stats_paired.json")
    write_json(leak, out / "leakage_check.json")
    figures(raw, keep, datasets, out)
    xd = cross_dataset(cfg, out, flog)
    write_json(xd, out / "cross_dataset.json")
    write_json({"seeds": seeds, "datasets": datasets, "B": B}, out / "run_meta.json")
    latest = cfg["paths"]["results"] / "benchmark" / "latest"
    if latest.exists():
        shutil.rmtree(latest)
    shutil.copytree(out, latest)
    flog.info("Benchmark xong: %s", out)
    return out


def _f1(y, pred):
    tp = (pred & (y == 1)).sum(); fp = (pred & (y == 0)).sum(); fn = (~pred & (y == 1)).sum()
    return float(2 * tp / (2 * tp + fp + fn)) if tp else 0.0


def leakage_report(core, val, test, has_str):
    tr = pd.concat([core, val])
    rep = {}
    if "domain" in test.columns:
        rep["exact_domain_overlap_test_train"] = int(test.domain.isin(tr.domain).sum())
        sk_tr = set(tr.domain.map(skeleton))
        sk_te = test.domain.map(skeleton)
        rep["test_pos_skeleton_seen_in_train(%)"] = float(100 * sk_te[test.label == 1].isin(sk_tr).mean())
        rep["test_neg_skeleton_seen_in_train(%)"] = float(100 * sk_te[test.label == 0].isin(sk_tr).mean())
    rep["pos_rate"] = {"core": float(core.label.mean()), "val": float(val.label.mean()), "test": float(test.label.mean())}
    return rep


def statistics(keep, datasets, out, B):
    res = {}
    for d in datasets:
        if (d, OURS) not in keep:
            continue
        o = keep[(d, OURS)]
        res[d] = {}
        for (dd, name), k in keep.items():
            if dd != d or name == OURS:
                continue
            pb = paired_bootstrap(o["y"], o["s"], k["s"], o["tau"], k["tau"], B=B, seed=0)
            b, c, p = mcnemar(o["y"], o["s"] >= o["tau"], k["s"] >= k["tau"])
            res[d][name] = pb | {"mcnemar": {"ours_right_base_wrong": b, "ours_wrong_base_right": c, "p": p}}
        # forest plot
        names = list(res[d])
        fig, ax = plt.subplots(1, 3, figsize=(13, 0.45 * len(names) + 1.5), sharey=True)
        for j, met in enumerate(["auroc", "auprc", "acc"]):
            his = np.array([res[d][n][met]["hi"] for n in names])
            los = np.array([res[d][n][met]["lo"] for n in names])
            # trục theo đa số baseline; điểm vượt khung (vd GaussianNB) được ghi giá trị ở mép phải
            right = max(np.sort(his)[-2] if len(his) > 1 else his.max(), 0) * 1.25 + 1e-3
            left = min(los.min(), 0) * 1.25 - 1e-3
            for i, n in enumerate(names):
                v = res[d][n][met]
                col = "#1f77b4" if v["lo"] > 0 else ("#d62728" if v["hi"] < 0 else "gray")
                if v["delta"] > right:
                    ax[j].annotate(f"{v['delta']:+.3f} →", (right, i), ha="right", va="center", fontsize=8, color=col)
                    continue
                ax[j].errorbar(v["delta"], i, xerr=[[v["delta"] - v["lo"]], [v["hi"] - v["delta"]]], fmt="o",
                               color=col, capsize=3)
            ax[j].set_xlim(left, right)
            ax[j].axvline(0, ls="--", c="k", lw=.8)
            ax[j].set_title(f"Δ{met.upper()} (LightGBM − baseline), CI 95%")
            ax[j].grid(alpha=.3)
        ax[0].set_yticks(range(len(names)))
        ax[0].set_yticklabels(names)
        plt.tight_layout()
        plt.savefig(out / "figures" / f"forest_{d}.png", dpi=140)
        plt.close()
    return res


def figures(raw, keep, datasets, out):
    fig_dir = out / "figures"
    for d in datasets:
        ks = {n: k for (dd, n), k in keep.items() if dd == d}
        if not ks:
            continue
        # ROC + PR
        fig, ax = plt.subplots(1, 2, figsize=(12, 5))
        for n, k in ks.items():
            fpr, tpr, _ = roc_curve(k["y"], k["s"])
            p, r, _ = precision_recall_curve(k["y"], k["s"])
            lw = 2.4 if n == OURS else 1.1
            ax[0].plot(fpr, tpr, lw=lw, label=f"{n} ({roc_auc_score(k['y'], k['s']):.3f})")
            ax[1].plot(r, p, lw=lw, label=f"{n} ({average_precision_score(k['y'], k['s']):.3f})")
        ax[0].plot([0, 1], [0, 1], "k--", lw=.7)
        ax[1].axhline(next(iter(ks.values()))["y"].mean(), ls="--", c="k", lw=.7)
        ax[0].set_xlabel("FPR"); ax[0].set_ylabel("TPR"); ax[0].set_title(f"ROC – {d} (test)")
        ax[1].set_xlabel("Recall"); ax[1].set_ylabel("Precision"); ax[1].set_title(f"PR – {d} (test)")
        for a in ax:
            a.legend(fontsize=7, loc="lower right" if a is ax[0] else "lower left"); a.grid(alpha=.3)
        plt.tight_layout(); plt.savefig(fig_dir / f"roc_pr_{d}.png", dpi=140); plt.close()
        # Reliability + DCA cho mô hình của đề tài và baseline mạnh nhất
        sub = raw[(raw.dataset == d) & (raw.model != OURS)].groupby("model")["AUROC"].mean()
        best = sub.idxmax()
        fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
        for n in (OURS, best):
            y, s = ks[n]["y"], np.clip(ks[n]["s"], 0, 1)
            edges = np.linspace(0, 1, 11)
            idx = np.clip(np.digitize(s, edges[1:-1]), 0, 9)
            xs = [s[idx == b].mean() for b in range(10) if (idx == b).any()]
            ys = [y[idx == b].mean() for b in range(10) if (idx == b).any()]
            ax[0].plot(xs, ys, "o-", label=f"{n} (ECE={ece(y, s):.3f}, Brier={brier_score_loss(y, s):.3f})")
            th = np.linspace(0.01, 0.95, 95)
            ax[1].plot(th, net_benefit(y, s, th), label=n)
        y = ks[OURS]["y"]
        th = np.linspace(0.01, 0.95, 95)
        ax[1].plot(th, y.mean() - (1 - y.mean()) * th / (1 - th), "k:", label="Gắn cờ tất cả")
        ax[1].axhline(0, c="k", lw=.8, label="Không gắn cờ")
        ax[0].plot([0, 1], [0, 1], "k--", lw=.7)
        ax[0].set_title(f"Reliability diagram – {d}"); ax[0].set_xlabel("Xác suất dự đoán"); ax[0].set_ylabel("Tần suất thực")
        ax[1].set_ylim(-0.05, max(y.mean(), 0.05) * 1.15); ax[1].set_title(f"Decision curve – {d}")
        ax[1].set_xlabel("Ngưỡng xác suất"); ax[1].set_ylabel("Net benefit")
        for a in ax:
            a.legend(fontsize=7); a.grid(alpha=.3)
        plt.tight_layout(); plt.savefig(fig_dir / f"calib_dca_{d}.png", dpi=140); plt.close()
        # Ổn định theo seed
        sub = raw[raw.dataset == d]
        order = sub.groupby("model")["AUROC"].mean().sort_values().index.tolist()
        fig, ax = plt.subplots(1, 3, figsize=(13, 0.4 * len(order) + 1.8), sharey=True)
        for j, met in enumerate(["AUROC", "AUPRC", "TEST_ACC"]):
            ax[j].boxplot([sub[sub.model == n][met].values for n in order], vert=False, tick_labels=order)
            ax[j].set_title(f"{met} qua các seed"); ax[j].grid(alpha=.3)
        plt.tight_layout(); plt.savefig(fig_dir / f"seed_stability_{d}.png", dpi=140); plt.close()
        # Theo độ dài tên miền
        if "sld_len" in ks[OURS]["test"].columns:
            t = ks[OURS]["test"]
            bins = pd.cut(t["sld_len"], [0, 6, 10, 15, 20, 200], labels=["≤6", "7–10", "11–15", "16–20", ">20"])
            rows = []
            for n in (OURS, best, "LR"):
                if n not in ks:
                    continue
                for b in bins.cat.categories:
                    msk = (bins == b).values
                    yy = ks[n]["y"][msk]
                    if yy.min() != yy.max():
                        rows.append({"model": n, "bin": b, "AUROC": roc_auc_score(yy, ks[n]["s"][msk]), "n": int(msk.sum())})
            dfb = pd.DataFrame(rows)
            if len(dfb):
                dfb.to_csv(out / f"auroc_by_length_{d}.csv", index=False)
                piv = dfb.pivot(index="bin", columns="model", values="AUROC").reindex(list(bins.cat.categories))
                piv.plot.bar(figsize=(7, 3.8)); plt.ylabel("AUROC"); plt.ylim(0.5, 1.0)
                plt.title(f"AUROC theo độ dài SLD – {d}"); plt.grid(alpha=.3); plt.tight_layout()
                plt.savefig(fig_dir / f"auroc_by_length_{d}.png", dpi=140); plt.close()


def cross_dataset(cfg, out, flog):
    """Tổng quát hoá chéo tập (chỉ đặc trưng lexical/chuỗi): train trên A, test trên B (đã loại tên miền trùng)."""
    res = []
    A_core, A_val, A_test, featsA, _ = ours(cfg, cfg["seeds"][0], "lexical")
    B_core, B_val, B_test, featsB, _ = phiusiil(cfg, cfg["seeds"][0])
    A_tr = pd.concat([A_core, A_val]); B_tr = pd.concat([B_core, B_val])
    pairs = [("ours_lexical", A_tr, "phiusiil", B_test[~B_test.domain.isin(A_tr.domain)]),
             ("phiusiil", B_tr, "ours_lexical", A_test[~A_test.domain.isin(B_tr.domain)])]
    for src, tr, dst, te in pairs:
        for name in ["LR", "RandomForest", OURS, "CharNgram-LR", "CharCNN"]:
            m = make_model(name, featsA, cfg["seeds"][0], cfg)
            m.fit(tr, tr.label.values)
            s = m.predict_proba(te)
            r = {"train": src, "test": dst, "model": name, "n_test": len(te), "pos_rate": float(te.label.mean()),
                 "AUROC": float(roc_auc_score(te.label, s)), "AUPRC": float(average_precision_score(te.label, s))}
            res.append(r)
            flog.info("[cross] %s -> %s %-14s AUROC=%.4f AUPRC=%.4f", src, dst, name, r["AUROC"], r["AUPRC"])
    return res
