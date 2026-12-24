"""Hình minh hoạ cho báo cáo: khảo sát, phân bố dữ liệu, phân bố theo split, kiến trúc mô hình.
Chạy: python scripts/make_figures.py  -> results/figures_report/*.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nrdphish.common import load_config  # noqa: E402
from nrdphish.experiments import reassign_benign_time, time_split  # noqa: E402

OUT = ROOT / "results" / "figures_report"
OUT.mkdir(parents=True, exist_ok=True)
C_P, C_B = "#d62728", "#1f77b4"


def survey():
    s = pd.read_csv(ROOT / "data" / "survey" / "survey_models.csv")
    s = s[s["metric"].str.startswith("Accuracy", na=False) & s["value"].notna()].sort_values(["year", "value"])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    colors = plt.cm.viridis(np.linspace(0.15, 0.85, len(s)))
    y = np.arange(len(s))[::-1]
    ax.barh(y, s["value"], color=colors)
    for yy, v, mt in zip(y, s["value"], s["metric"]):
        ax.text(v + 0.1, yy, f"{v:.2f}%" + ("  (ANN, chỉ URL)" if "ANN" in mt else ""), va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.year} – {r.short}: {r.model}" for r in s.itertuples()], fontsize=8)
    ax.set_xlim(84, 101.5)
    ax.set_xlabel("Accuracy công bố trong abstract (%)")
    fig.suptitle("Hiệu năng công bố của các mô hình phát hiện phishing URL/tên miền (2020–2025)\n"
                 "mỗi công trình dùng bộ dữ liệu riêng → KHÔNG so sánh trực tiếp được", fontsize=10)
    ax.grid(axis="x", alpha=.3)
    plt.tight_layout(); plt.savefig(OUT / "survey_accuracy.png", dpi=150); plt.close()


def data_dist(cfg):
    X = pd.read_parquet(cfg["paths"]["processed"] / "features_lex.parquet")
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.5))
    for lab, c, name in ((0, C_B, "Benign (Tranco)"), (1, C_P, "Phishing (PhishTank)")):
        d = X[X.label == lab]
        ax[0, 0].hist(d.sld_len.clip(upper=40), bins=40, alpha=.55, density=True, color=c, label=f"{name}, n={len(d):,}")
        ax[0, 1].hist(d.entropy, bins=40, alpha=.55, density=True, color=c, label=name)
    ax[0, 0].set_title("(a) Phân bố độ dài SLD theo lớp"); ax[0, 0].set_xlabel("số ký tự (cắt ở 40)")
    ax[0, 1].set_title("(b) Phân bố entropy Shannon của SLD"); ax[0, 1].set_xlabel("bit/ký tự")
    top = X.tld.value_counts().head(12).index
    t = X[X.tld.isin(top)].groupby(["tld", "label"]).size().unstack(fill_value=0)
    t = (t / X.groupby("label").size()).loc[top]
    t.plot.bar(ax=ax[1, 0], color=[C_B, C_P], width=.8)
    ax[1, 0].legend(["Benign", "Phishing"]); ax[1, 0].set_title("(c) 12 TLD phổ biến – tỉ lệ trong mỗi lớp")
    ax[1, 0].set_xlabel("")
    m = X[X.label == 1].set_index("obs_time").resample("QS").size()
    ax[1, 1].bar([str(q.date())[:7] for q in m.index], m.values, color=C_P)
    ax[1, 1].set_title("(d) Phishing tự đăng ký theo quý báo cáo")
    ax[1, 1].tick_params(axis="x", rotation=60, labelsize=7)
    for a in ax.ravel():
        a.grid(alpha=.3)
    ax[0, 0].legend(fontsize=8); ax[0, 1].legend(fontsize=8)
    plt.tight_layout(); plt.savefig(OUT / "data_distribution.png", dpi=150); plt.close()


def split_check(cfg):
    X = pd.read_parquet(cfg["paths"]["processed"] / "features_lex.parquet")
    D = reassign_benign_time(X, cfg["seeds"][0])
    core, val, _, test = time_split(D, cfg["split"]["test_fraction"])
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for d, n, c in ((core, "train (core)", "#2ca02c"), (val, "validation", "#ff7f0e"), (test, "test", "#9467bd")):
        ax[0].hist(d.sld_len.clip(upper=40), bins=40, density=True, histtype="step", lw=1.8, color=c,
                   label=f"{n}: n={len(d):,}, dương={d.label.mean():.3f}")
    ax[0].set_title("Phân bố độ dài SLD theo split (seed 2026)"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
    import matplotlib.dates as mdates
    x0 = core.obs_time.min()
    for i, (d, n, c) in enumerate(((core, "train (core)", "#2ca02c"), (val, "validation", "#ff7f0e"), (test, "test", "#9467bd"))):
        ax[1].plot([d.obs_time.min(), d.obs_time.max()], [i, i], lw=10, color=c, solid_capstyle="butt")
        # nhãn luôn đặt từ mép trái để không bị cắt ở cuối trục
        ax[1].text(x0, i + .3, f"{n}: {d.obs_time.min():%d/%m/%Y} → {d.obs_time.max():%d/%m/%Y}", fontsize=9, color=c)
    ax[1].xaxis.set_major_locator(mdates.YearLocator())
    ax[1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax[1].set_yticks([]); ax[1].set_ylim(-.6, 3); ax[1].set_title("Khoảng thời gian của từng split (không chồng lấn)")
    ax[1].grid(alpha=.3)
    plt.tight_layout(); plt.savefig(OUT / "split_check.png", dpi=150); plt.close()


def architecture():
    fig, ax = plt.subplots(figsize=(12, 6.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6.6); ax.axis("off")

    def box(x, y, w, h, text, fc, fs=9, bold=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12", fc=fc, ec="#333", lw=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else None, wrap=True)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, lw=1.3, color="#333"))

    box(0.1, 2.6, 2.2, 1.3, "Tên miền mới\n(eTLD+1)\nvd:\nallegro-pay24.sbs", "#f2f2f2", fs=8.5, bold=True)
    box(2.7, 4.4, 2.6, 1.6, "Nhánh LEXICAL (25)\nđộ dài, entropy, số/gạch,\nnguyên âm, từ khoá, TLD,\ntương tự 898 thương hiệu\n(Levenshtein)", "#dbe9f6")
    box(2.7, 0.5, 2.6, 1.7, "Nhánh ĐĂNG KÝ – RDAP (6)\ntuổi miền tại t_obs,\nthời hạn đăng ký, registrar,\nredact, khoá chuyển nhượng,\nsố NS khai báo", "#fde2cf")
    box(2.7, 2.55, 2.6, 1.4, "Kiểm soát rò rỉ:\nloại tín hiệu sau báo cáo\n(hold, NXDOMAIN, status)\nencoder fit trên train", "#eeeeee", fs=8)
    box(6.0, 2.4, 1.6, 1.7, "Ghép\nvector đặc trưng\nx ∈ ℝ³¹\n(+ biến phân loại)", "#e8f5e9")
    box(8.1, 2.3, 1.8, 1.9, "LightGBM\n600 cây, 31 lá\nF(x)=Σ f_m(x)\nlog-loss có trọng số\nscale_pos_weight", "#c8e6c9", bold=True)
    box(10.3, 3.45, 1.55, 1.0, "p = σ(F(x))\nđiểm rủi ro", "#fff9c4")
    box(10.3, 1.9, 1.55, 1.15, "Quyết định\np ≥ τ*\n(τ* khoá trên\nvalidation)", "#ffe0b2")
    box(8.1, 0.25, 3.75, 1.1, "Giải thích hậu kiểm: TreeSHAP\n(toàn cục + 3 lý do/tên miền)\nĐánh giá: PR-AUC, Recall@FPR, bootstrap\nghép cặp, McNemar, ECE, DCA", "#ede7f6", fs=8)
    arrow(2.3, 3.25, 2.7, 5.2); arrow(2.3, 3.25, 2.7, 1.35)
    arrow(5.3, 5.2, 6.0, 3.6); arrow(5.3, 1.35, 6.0, 2.9)
    arrow(7.6, 3.25, 8.1, 3.25); arrow(9.9, 3.6, 10.3, 3.95); arrow(9.9, 2.9, 10.3, 2.5)
    arrow(9.0, 2.3, 9.0, 1.35)
    ax.text(6.0, 6.35, "Hình: Kiến trúc tổng thể mô hình phát hiện tên miền mới đăng ký nguy cơ phishing", ha="center",
            fontsize=11, weight="bold")
    plt.savefig(OUT / "architecture.png", dpi=150, bbox_inches="tight"); plt.close()


if __name__ == "__main__":
    cfg = load_config()
    survey(); data_dist(cfg); split_check(cfg); architecture()
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
