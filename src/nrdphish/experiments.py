"""Ma trận thí nghiệm có kiểm soát.

E1  Tập lexical (toàn bộ 17k tên miền)   : baseline LR, char n-gram LR, LightGBM lexical (+/- brand)
E2  Tập làm giàu (DNS + RDAP)            : LightGBM lex / lex+dns / full / full-noage / dns+rdap ; LR baseline
E3  Time-based split vs random split      : đo mức "lạc quan" của chia ngẫu nhiên
E4  Temporal drift                        : train <= 2025, test từng quý 2026 + PSI đặc trưng
E5  Phân tích lỗi, SHAP, NRD vs non-NRD, chi phí tính toán
Mỗi cấu hình chạy với 5 seed; seed thay đổi cả seed mô hình lẫn việc gán thời điểm quan sát cho benign.
"""
from __future__ import annotations

import json
import shutil
import time
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import precision_recall_curve  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402

from .common import ROOT, environment_info, get_logger, set_seed, write_json  # noqa: E402
from .enrich import JsonlCache  # noqa: E402
from .features import (AGE_FEATURES, BRAND_FEATURES, build_feature_table, feature_groups,  # noqa: E402
                       is_live, load_brands)
from .metrics import all_metrics, bootstrap_ci, psi, recall_at_fpr, threshold_at_fpr  # noqa: E402
from .models import CharNgramModel, LGBMModel, LogRegModel  # noqa: E402

log = get_logger("nrdphish.exp")


# ----------------------------------------------------------------------------- data
def load_tables(cfg) -> tuple[pd.DataFrame, pd.DataFrame]:
    proc, interim = cfg["paths"]["processed"], cfg["paths"]["interim"]
    brands = load_brands(proc / "brand_reference.txt")
    df = pd.read_parquet(proc / "domains.parquet")
    p_lex = proc / "features_lex.parquet"
    if p_lex.exists():
        X_lex = pd.read_parquet(p_lex)
    else:
        t0 = time.time()
        X_lex = build_feature_table(df, brands)
        log.info("Lexical features: %d dòng, %.2f ms/tên miền", len(df), 1000 * (time.time() - t0) / len(df))
        X_lex = pd.concat([df.reset_index(drop=True), X_lex], axis=1)
        X_lex.to_parquet(p_lex, index=False)

    sample = pd.read_parquet(proc / "enrich_sample.parquet")
    dns = JsonlCache(interim / "dns_cache.jsonl").data
    rdap = JsonlCache(interim / "rdap_cache.jsonl").data
    sample = sample[sample["domain"].isin(dns.keys()) & sample["domain"].isin(rdap.keys())].reset_index(drop=True)
    # Chỉ giữ TLD có máy chủ RDAP công khai (IANA bootstrap). Nhiều ccTLD (.de, .ru, .uk, .jp...) không có
    # -> nếu giữ lại, cờ "không có RDAP" thành proxy của lớp benign (benign nhiều ccTLD hơn) => thiên lệch.
    st = sample["domain"].map(lambda d: rdap[d].get("rdap_status"))
    log.info("Loại %d tên miền không có máy chủ RDAP (%.1f%% phishing / %.1f%% benign)",
             (st == "no_rdap_server").sum(),
             100 * ((st == "no_rdap_server") & (sample.label == 1)).sum() / max((sample.label == 1).sum(), 1),
             100 * ((st == "no_rdap_server") & (sample.label == 0)).sum() / max((sample.label == 0).sum(), 1))
    # Chỉ giữ bản ghi RDAP thành công: lỗi 429/403/timeout phân bố KHÁC NHAU theo registry (vd .au chủ yếu benign,
    # .top/.shop chủ yếu phishing) -> "RDAP lỗi" sẽ thành proxy nhãn; 'not_found' của phishing là miền đã bị xoá
    # (thông tin sau báo cáo). Thống kê bị loại được ghi vào log để báo cáo.
    dropped = pd.crosstab(st[st != "ok"], sample.label[st != "ok"])
    log.info("Loại khỏi tập làm giàu (RDAP không thành công):\n%s", dropped.to_string())
    dropped.to_csv(cfg["paths"]["results"] / "enrich_excluded_by_rdap_status.csv")
    sample = sample[st == "ok"].reset_index(drop=True)
    X_en = build_feature_table(sample, brands, dns, rdap)
    X_en = pd.concat([sample.reset_index(drop=True), X_en], axis=1)
    X_en.to_parquet(proc / "features_enriched.parquet", index=False)
    return X_lex, X_en


def reassign_benign_time(D: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Gán lại thời điểm quan sát cho benign theo phân phối thời gian của phishing (nguồn ngẫu nhiên dữ liệu).

    Nếu biết ngày tạo miền (RDAP), lấy mẫu CÓ ĐIỀU KIỆN obs_time >= created: một tên miền không thể được
    quan sát trước khi tồn tại (tránh artefact "tuổi âm" chỉ có ở benign)."""
    D = D.copy()
    rng = np.random.default_rng(seed)
    pos_t = np.sort(D.loc[D.label == 1, "obs_time"].dt.tz_convert(None).to_numpy())
    m = (D.label == 0).to_numpy()
    n = len(pos_t)
    lo = np.zeros(m.sum(), dtype=int)
    if "created_ts" in D.columns:
        ct = D.loc[m, "created_ts"].dt.tz_convert(None).to_numpy()
        known = ~pd.isna(ct)
        lo[known] = np.searchsorted(pos_t, ct[known])
    lo = np.minimum(lo, n - 1)          # miền tạo sau mốc phishing cuối -> mốc cuối cùng
    idx = lo + (rng.random(m.sum()) * (n - lo)).astype(int)
    D.loc[m, "obs_time"] = pd.to_datetime(pos_t[np.minimum(idx, n - 1)], utc=True)
    if "age_days" in D.columns and "created_ts" in D.columns:
        age = (pd.to_datetime(D.loc[m, "obs_time"], utc=True) - D.loc[m, "created_ts"]).dt.total_seconds() / 86400
        D.loc[m, "age_days"] = age.where(age >= -1)
    return D.sort_values("obs_time", kind="stable").reset_index(drop=True)


def time_split(D: pd.DataFrame, test_fraction: float, val_fraction: float = 0.15):
    """Chia theo thời gian: test = khoảng thời gian muộn nhất. Không có tên miền nào nằm ở 2 phía."""
    cut = D["obs_time"].quantile(1 - test_fraction)
    train, test = D[D.obs_time < cut], D[D.obs_time >= cut]
    vcut = train["obs_time"].quantile(1 - val_fraction)
    core, val = train[train.obs_time < vcut], train[train.obs_time >= vcut]
    assert set(train.domain).isdisjoint(test.domain)
    assert train.obs_time.max() <= test.obs_time.min()
    return core, val, train, test


# ----------------------------------------------------------------------------- models
def model_specs(cfg, groups: dict, dataset: str) -> dict:
    lex, dns_, rdap, post = groups["lex"], groups["dns"], groups["rdap"], groups["post_report"]
    lex_nobrand = [c for c in lex if c not in BRAND_FEATURES]
    rdap_noage = [c for c in rdap if c not in AGE_FEATURES]
    lg, lr = cfg["model"]["lgbm"], cfg["model"]["logreg"]

    def L(f):
        return lambda s: LGBMModel(f, lg, s)

    if dataset == "lexical":
        return {"B0_LR_lexical": lambda s: LogRegModel(lex, lr, s),
                "B1_LR_char_ngram": lambda s: CharNgramModel(lr, s),
                "M1_LGBM_lexical_nobrand": L(lex_nobrand),
                "M2_LGBM_lexical": L(lex)}
    if dataset == "enriched":
        return {"B0_LR_lexical": lambda s: LogRegModel(lex, lr, s),
                "B1_LR_char_ngram": lambda s: CharNgramModel(lr, s),
                "M2_LGBM_lexical": L(lex),
                "M4_LGBM_lex_rdap": L(lex + rdap),                 # mô hình chính (triển khai được)
                "A1_LGBM_lex_rdap_noage": L(lex + rdap_noage),     # ablation: bỏ tuổi miền
                "A2_LGBM_rdap_only": L(rdap),                      # ablation: bỏ lexical
                "L0_LGBM_LEAKY_all": L(lex + dns_ + rdap + post)}  # MINH HOẠ rò rỉ (không dùng để kết luận)
    if dataset == "enriched_live":
        return {"B0_LR_lexical": lambda s: LogRegModel(lex, lr, s),
                "M2_LGBM_lexical": L(lex),
                "M3_LGBM_lex_dns": L(lex + dns_),
                "M5_LGBM_lex_dns_rdap": L(lex + dns_ + rdap),
                "A3_LGBM_lex_dns_rdap_noage": L(lex + dns_ + rdap_noage)}
    raise ValueError(dataset)


CV_MODELS = {"lexical": ["B0_LR_lexical", "B1_LR_char_ngram", "M2_LGBM_lexical"],
             "enriched": ["B0_LR_lexical", "M2_LGBM_lexical", "M4_LGBM_lex_rdap"],
             "enriched_live": ["M2_LGBM_lexical", "M5_LGBM_lex_dns_rdap"]}


def fit_eval(make, core, val, test, fprs, seed):
    t0 = time.time()
    m = make(seed).fit(core, core["label"].values)
    train_s = time.time() - t0
    thr = threshold_at_fpr(val["label"].values, m.predict_proba(val), 0.01)
    t1 = time.time()
    s = m.predict_proba(test)
    infer_ms = 1000 * (time.time() - t1) / max(len(test), 1)
    met = all_metrics(test["label"].values, s, fprs, thr)
    met.update({"train_seconds": train_s, "infer_ms_per_domain": infer_ms, "seed": seed})
    return m, s, met


def summarize(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    keys = ["pr_auc", "roc_auc", "recall@fpr0.001", "recall@fpr0.01", "precision", "recall", "f1", "fpr",
            "brier", "train_seconds", "infer_ms_per_domain"]
    agg = df.groupby(["dataset", "split", "model"])[keys].agg(["mean", "std"])
    agg.columns = [f"{a}_{b}" for a, b in agg.columns]
    return agg.reset_index()


# ----------------------------------------------------------------------------- main
def run_all(cfg, quick: bool = False):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = cfg["paths"]["results"] / f"run_{stamp}"
    (out / "figures").mkdir(parents=True, exist_ok=True)
    flog = get_logger("nrdphish.exp", out / "run.log")
    shutil.copy(ROOT / "configs" / "config.yaml", out / "config.yaml")
    write_json(environment_info(), out / "environment.json")

    seeds = cfg["seeds"][:2] if quick else cfg["seeds"]
    n_boot = 100 if quick else cfg["eval"]["bootstrap"]
    fprs = cfg["eval"]["fpr_targets"]
    X_lex, X_en = load_tables(cfg)
    # giữ mốc 'created' để tính lại age khi gán lại thời gian benign
    rd = JsonlCache(cfg["paths"]["interim"] / "rdap_cache.jsonl").data
    X_en["created_ts"] = pd.to_datetime(X_en["domain"].map(lambda d: (rd.get(d) or {}).get("created")),
                                        utc=True, errors="coerce")
    groups = feature_groups(X_en.columns)
    write_json(groups, out / "feature_groups.json")
    X_live = X_en[is_live(X_en)].reset_index(drop=True)
    flog.info("Tập lexical: %d (%d phish) | làm giàu: %d (%d phish) | làm giàu-còn sống: %d (%d phish)",
              len(X_lex), X_lex.label.sum(), len(X_en), X_en.label.sum(), len(X_live), X_live.label.sum())
    datasets = {"lexical": X_lex, "enriched": X_en, "enriched_live": X_live}

    rows, preds = [], {}
    for dname, D0 in datasets.items():
        specs = model_specs(cfg, groups, dname)
        for seed in seeds:
            set_seed(seed)
            D = reassign_benign_time(D0, seed)
            core, val, train, test = time_split(D, cfg["split"]["test_fraction"])
            if seed == seeds[0]:
                flog.info("[%s] time split: core=%d val=%d test=%d, test từ %s", dname, len(core), len(val),
                          len(test), test.obs_time.min())
            for name, make in specs.items():
                m, s, met = fit_eval(make, core, val, test, fprs, seed)
                met.update({"dataset": dname, "split": "time", "model": name})
                if seed == seeds[0]:
                    met["pr_auc_ci95"] = bootstrap_ci(test.label.values, s,
                                                      lambda y, p: all_metrics(y, p, ())["pr_auc"], n_boot, seed)
                    met["recall@fpr0.01_ci95"] = bootstrap_ci(test.label.values, s,
                                                              lambda y, p: recall_at_fpr(y, p, 0.01), n_boot, seed)
                    preds[(dname, name)] = (test, s, m, met["threshold"])
                rows.append(met)
                flog.info("[%s|time|seed %d] %-26s PR-AUC=%.4f R@1%%FPR=%.4f R@0.1%%FPR=%.4f", dname, seed, name,
                          met["pr_auc"], met["recall@fpr0.01"], met["recall@fpr0.001"])
            # E3: random split (5-fold phân tầng) cho 2 mô hình chính
            if seed == seeds[0]:
                main = CV_MODELS[dname]
                skf = StratifiedKFold(5, shuffle=True, random_state=seed)
                for fold, (tr_i, te_i) in enumerate(skf.split(D, D.label)):
                    tr, te = D.iloc[tr_i], D.iloc[te_i]
                    vmask = np.random.default_rng(fold).random(len(tr)) < 0.15
                    for name in main:
                        _, _, met = fit_eval(specs[name], tr[~vmask], tr[vmask], te, fprs, seed)
                        met.update({"dataset": dname, "split": "random_cv", "model": name, "fold": fold})
                        rows.append(met)

    raw = pd.DataFrame(rows)
    raw.to_csv(out / "results_raw.csv", index=False)
    summ = summarize(rows)
    summ.to_csv(out / "results_summary.csv", index=False)
    flog.info("\n%s", summ[["dataset", "split", "model", "pr_auc_mean", "pr_auc_std", "recall@fpr0.01_mean",
                            "recall@fpr0.001_mean"]].to_string())

    plot_pr(preds, out / "figures")
    error_analysis(preds, X_en, out, flog)
    drift(cfg, datasets, groups, out, flog)
    cost(preds, out)
    write_json({"run": str(out), "seeds": seeds, "n_boot": n_boot}, out / "run_meta.json")
    latest = cfg["paths"]["results"] / "latest"
    if latest.exists():
        shutil.rmtree(latest)
    shutil.copytree(out, latest)
    flog.info("Hoàn tất. Kết quả: %s", out)
    return out


# ----------------------------------------------------------------------------- analyses
def plot_pr(preds, figdir: Path):
    for dname in ("lexical", "enriched", "enriched_live"):
        plt.figure(figsize=(6.5, 5))
        for (d, name), (test, s, _, _) in preds.items():
            if d != dname:
                continue
            p, r, _ = precision_recall_curve(test.label.values, s)
            plt.plot(r, p, label=name, lw=1.4)
        plt.xlabel("Recall"); plt.ylabel("Precision"); plt.title(f"PR curve – tập {dname} (time split)")
        plt.legend(fontsize=7, loc="lower left"); plt.grid(alpha=.3); plt.tight_layout()
        plt.savefig(figdir / f"pr_{dname}.png", dpi=150); plt.close()


def error_analysis(preds, X_en, out: Path, flog):
    test, s, m, thr = preds[("enriched", "M4_LGBM_lex_rdap")]
    t = test.copy(); t["score"] = s; t["pred"] = (s >= thr).astype(int)
    contrib = m.contributions(test)
    # 3 đặc trưng có |SHAP| lớn nhất, hiển thị GIÁ TRỊ CÓ DẤU (+ đẩy về phishing, - đẩy về benign)
    top = contrib.apply(lambda r: ", ".join(f"{k}={r[k]:+.2f}" for k in r.abs().nlargest(3).index), axis=1)
    t["top_shap"] = top.values
    cols = ["domain", "label", "score", "pred", "tld", "age_days", "registrar", "ns_provider", "target", "top_shap"]
    fn = t[(t.label == 1) & (t.pred == 0)].sort_values("score")
    fp = t[(t.label == 0) & (t.pred == 1)].sort_values("score", ascending=False)
    fn[cols].head(60).to_csv(out / "errors_false_negatives.csv", index=False)
    fp[cols].head(60).to_csv(out / "errors_false_positives.csv", index=False)

    # NRD vs non-NRD trong phishing test
    ph = t[t.label == 1].copy()
    ph["age_bucket"] = pd.cut(ph["age_days"], [-2, 7, 30, 90, 365, 1e6],
                              labels=["<=7d", "8-30d", "31-90d", "91-365d", ">1y"])
    ph.loc[ph["age_days"].isna(), "age_bucket"] = np.nan
    by_age = ph.groupby("age_bucket", observed=False)["pred"].agg(["size", "mean"]).rename(
        columns={"size": "n", "mean": "recall"})
    unk = ph[ph["age_days"].isna()]
    by_age.loc["unknown/reregistered"] = [len(unk), unk["pred"].mean() if len(unk) else np.nan]
    bn = t[t.label == 0].copy()
    bn["age_bucket"] = pd.cut(bn["age_days"], [-2, 30, 365, 3 * 365, 1e6], labels=["<=30d", "31-365d", "1-3y", ">3y"])
    fpr_by_age = bn.groupby("age_bucket", observed=False)["pred"].agg(["size", "mean"]).rename(
        columns={"size": "n", "mean": "fpr"})
    by_tld = t[t.label == 1].groupby("tld")["pred"].agg(["size", "mean"]).sort_values("size", ascending=False).head(15)
    by_tld.columns = ["n", "recall"]
    fp_tld = t[t.label == 0].groupby("tld")["pred"].agg(["size", "mean"]).sort_values("size", ascending=False).head(15)
    fp_tld.columns = ["n", "fpr"]
    imp = m.importance()
    shap_abs = contrib.abs().mean().sort_values(ascending=False)
    res = {"threshold": thr, "n_fn": int(len(fn)), "n_fp": int(len(fp)),
           "recall_by_age": by_age.reset_index().astype({"age_bucket": str}).to_dict("records"),
           "benign_fpr_by_age": fpr_by_age.reset_index().astype({"age_bucket": str}).to_dict("records"),
           "recall_by_tld": by_tld.reset_index().to_dict("records"),
           "fpr_by_tld": fp_tld.reset_index().to_dict("records"),
           "gain_importance_top20": imp.head(20).to_dict(),
           "mean_abs_shap_top20": shap_abs.head(20).to_dict()}
    write_json(res, out / "error_analysis.json")

    plt.figure(figsize=(6.5, 6))
    shap_abs.head(20)[::-1].plot.barh()
    plt.xlabel("mean |SHAP|"); plt.title("Đóng góp đặc trưng (mean |SHAP|) – M4_LGBM_lex_rdap"); plt.tight_layout()
    plt.savefig(out / "figures" / "shap_importance.png", dpi=150); plt.close()

    # lexical-only: brand vs nobrand -> lỗi khác nhau ra sao
    flog.info("Error analysis: FN=%d FP=%d (ngưỡng %.4f)", len(fn), len(fp), thr)


DRIFT_MODELS = {"lexical": ["B0_LR_lexical", "B1_LR_char_ngram", "M2_LGBM_lexical"],
                "enriched": ["M2_LGBM_lexical", "M4_LGBM_lex_rdap", "A1_LGBM_lex_rdap_noage"]}
PSI_FEATURES = ["sld_len", "entropy", "n_hyphens", "digit_ratio", "kw_hits", "brand_min_lev_norm",
                "brand_contained", "age_days", "reg_term_days", "redacted", "rdap_n_ns"]


def _cat_psi(a: pd.Series, b: pd.Series) -> float:
    pa = a.fillna("?").value_counts(normalize=True)
    pb = b.fillna("?").value_counts(normalize=True)
    k = pa.index.union(pb.index)
    pa = pa.reindex(k).fillna(0).clip(1e-4)
    pb = pb.reindex(k).fillna(0).clip(1e-4)
    return float(((pb - pa) * np.log(pb / pa)).sum())


def drift(cfg, datasets, groups, out: Path, flog):
    """E4: train trên dữ liệu đến hết 2025, đánh giá từng quý 2026 (ngưỡng cố định từ validation 2025)."""
    until = pd.Timestamp(cfg["split"]["drift_train_until"], tz="UTC") + pd.Timedelta(days=1)
    freq = cfg["split"]["drift_window"]
    rows, psi_rows = [], []
    for dname, names in DRIFT_MODELS.items():
        specs = model_specs(cfg, groups, dname)
        for seed in cfg["seeds"][:3]:
            D = reassign_benign_time(datasets[dname], seed)
            tr = D[D.obs_time < until]
            vmask = (tr.obs_time >= tr.obs_time.quantile(0.85)).to_numpy()
            if seed == cfg["seeds"][0]:
                flog.info("[drift|%s] train <= 2025: %d (%d phish)", dname, len(tr), tr.label.sum())
            for name in names:
                m = specs[name](seed).fit(tr[~vmask], tr[~vmask].label.values)
                thr = threshold_at_fpr(tr[vmask].label.values, m.predict_proba(tr[vmask]), 0.01)
                for q, te in D[D.obs_time >= until].groupby(pd.Grouper(key="obs_time", freq=freq)):
                    if te.label.sum() < 10:
                        continue
                    met = all_metrics(te.label.values, m.predict_proba(te), cfg["eval"]["fpr_targets"], thr)
                    met.update({"dataset": dname, "model": name, "seed": seed, "quarter": str(q.date())})
                    rows.append(met)
            if seed == cfg["seeds"][0] and dname == "enriched":
                ptr = tr[tr.label == 1]
                post = D[(D.obs_time >= until) & (D.label == 1)]
                for q, te in post.groupby(pd.Grouper(key="obs_time", freq=freq)):
                    for f in PSI_FEATURES:
                        psi_rows.append({"quarter": str(q.date()), "feature": f,
                                         "psi": psi(ptr[f].values, te[f].values)})
                    psi_rows.append({"quarter": str(q.date()), "feature": "tld (categorical)",
                                     "psi": _cat_psi(ptr.tld, te.tld)})
                    psi_rows.append({"quarter": str(q.date()), "feature": "target brand (categorical)",
                                     "psi": _cat_psi(ptr.target, te.target)})
                    psi_rows.append({"quarter": str(q.date()), "feature": "registrar (categorical)",
                                     "psi": _cat_psi(ptr.registrar, te.registrar)})
    dr = pd.DataFrame(rows)
    dr.to_csv(out / "drift_raw.csv", index=False)
    agg = dr.groupby(["dataset", "model", "quarter"])[["pr_auc", "recall@fpr0.01", "recall", "fpr", "n_pos", "n"]].agg(
        ["mean", "std"])
    agg.columns = [f"{a}_{b}" for a, b in agg.columns]
    agg = agg.reset_index()
    agg.to_csv(out / "drift_summary.csv", index=False)
    pd.DataFrame(psi_rows).pivot(index="feature", columns="quarter", values="psi").to_csv(out / "drift_psi.csv")
    flog.info("Drift:\n%s", agg[["dataset", "model", "quarter", "n_pos_mean", "pr_auc_mean", "recall@fpr0.01_mean",
                                 "recall_mean", "fpr_mean"]].to_string())

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for (d, mname), g in agg.groupby(["dataset", "model"]):
        ax[0].errorbar(g.quarter, g.pr_auc_mean, yerr=g.pr_auc_std, marker="o", label=f"{d}:{mname}", capsize=3)
        ax[1].errorbar(g.quarter, g["recall@fpr0.01_mean"], yerr=g["recall@fpr0.01_std"], marker="o",
                       label=f"{d}:{mname}", capsize=3)
    ax[0].set_title("PR-AUC theo quý 2026 (train <= 2025)")
    ax[1].set_title("Recall @ FPR=1% theo quý 2026")
    for a in ax:
        a.grid(alpha=.3)
        a.tick_params(axis="x", rotation=20)
    ax[0].legend(fontsize=6.5)
    plt.tight_layout()
    plt.savefig(out / "figures" / "drift.png", dpi=150)
    plt.close()


def cost(preds, out: Path):
    from .common import load_config  # noqa
    rows = []
    for (d, name), (test, s, m, _) in preds.items():
        import pickle
        size = len(pickle.dumps(m))
        rows.append({"dataset": d, "model": name, "model_bytes": size})
    pd.DataFrame(rows).to_csv(out / "model_sizes.csv", index=False)
