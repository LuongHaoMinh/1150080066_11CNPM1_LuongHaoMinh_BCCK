"""Sinh các bảng Markdown từ results/latest (+ results/measurement) -> results/latest/tables.md.

Chạy: python scripts/make_tables.py
Mục đích: số liệu trong báo cáo được lấy trực tiếp từ file kết quả, không chép tay.
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "latest"


def f(x, d=3):
    try:
        return "—" if pd.isna(x) else f"{x:.{d}f}"
    except TypeError:
        return str(x)


def pm(m, s, d=3):
    return f"{f(m, d)} ± {f(s, d)}"


def main():
    out = []
    raw = pd.read_csv(RES / "results_raw.csv")
    summ = pd.read_csv(RES / "results_summary.csv")
    first = raw[(raw.split == "time")].sort_values("seed").groupby(["dataset", "model"]).head(1)

    # Kích thước tập
    sizes = raw[raw.split == "time"].groupby("dataset").agg(n=("n", "first"), n_pos=("n_pos", "first"))
    out.append("## Kích thước tập test (time split, seed đầu)\n")
    out.append("| Tập | n test | dương | tỉ lệ dương |\n|---|---|---|---|")
    for d, r in sizes.iterrows():
        out.append(f"| {d} | {r.n} | {r.n_pos} | {r.n_pos / r.n:.3f} |")

    for ds in ["lexical", "enriched", "enriched_live"]:
        out.append(f"\n## Kết quả time split – tập {ds} (mean ± std, {raw.seed.nunique()} seed)\n")
        out.append("| Mô hình | PR-AUC | CI95 PR-AUC (seed đầu) | Recall@FPR 0,1% | Recall@FPR 1% | CI95 R@1% | "
                   "Precision@thr | Recall@thr | FPR thực tế@thr | ROC-AUC |")
        out.append("|---|---|---|---|---|---|---|---|---|---|")
        s = summ[(summ.dataset == ds) & (summ.split == "time")].sort_values("pr_auc_mean", ascending=False)
        for _, r in s.iterrows():
            fr = first[(first.dataset == ds) & (first.model == r.model)].iloc[0]
            ci = ast.literal_eval(fr["pr_auc_ci95"]) if isinstance(fr["pr_auc_ci95"], str) else (None, None)
            ci2 = ast.literal_eval(fr["recall@fpr0.01_ci95"]) if isinstance(fr["recall@fpr0.01_ci95"], str) else (None, None)
            out.append(f"| {r.model} | {pm(r.pr_auc_mean, r.pr_auc_std)} | [{f(ci[0])}, {f(ci[1])}] | "
                       f"{pm(r['recall@fpr0.001_mean'], r['recall@fpr0.001_std'])} | "
                       f"{pm(r['recall@fpr0.01_mean'], r['recall@fpr0.01_std'])} | [{f(ci2[0])}, {f(ci2[1])}] | "
                       f"{f(r.precision_mean)} | {f(r.recall_mean)} | {f(r.fpr_mean, 4)} | {f(r.roc_auc_mean)} |")

    out.append("\n## Time split vs random 5-fold CV (PR-AUC, Recall@FPR 1%)\n")
    out.append("| Tập | Mô hình | PR-AUC time | PR-AUC random CV | R@1% time | R@1% random CV |\n|---|---|---|---|---|---|")
    cv = summ[summ.split == "random_cv"]
    for _, r in cv.iterrows():
        t = summ[(summ.dataset == r.dataset) & (summ.model == r.model) & (summ.split == "time")].iloc[0]
        out.append(f"| {r.dataset} | {r.model} | {pm(t.pr_auc_mean, t.pr_auc_std)} | {pm(r.pr_auc_mean, r.pr_auc_std)} | "
                   f"{f(t['recall@fpr0.01_mean'])} | {f(r['recall@fpr0.01_mean'])} |")

    out.append("\n## Chi phí (mean qua seed)\n")
    out.append("| Tập | Mô hình | Train (s) | Suy luận (ms/tên miền) |\n|---|---|---|---|")
    for _, r in summ[summ.split == "time"].iterrows():
        out.append(f"| {r.dataset} | {r.model} | {f(r.train_seconds_mean, 2)} | {f(r.infer_ms_per_domain_mean, 4)} |")
    if (RES / "model_sizes.csv").exists():
        ms = pd.read_csv(RES / "model_sizes.csv")
        out.append("\n| Tập | Mô hình | Kích thước (KB, pickle) |\n|---|---|---|")
        for _, r in ms.iterrows():
            out.append(f"| {r.dataset} | {r.model} | {r.model_bytes / 1024:.0f} |")

    dr = pd.read_csv(RES / "drift_summary.csv")
    out.append("\n## Temporal drift (train ≤ 2025, mean ± std 3 seed)\n")
    out.append("| Tập | Mô hình | Quý | n dương | PR-AUC | Recall@FPR1% | Recall@thr | FPR@thr |\n|---|---|---|---|---|---|---|---|")
    for _, r in dr.iterrows():
        out.append(f"| {r.dataset} | {r.model} | {r.quarter} | {int(r.n_pos_mean)} | {pm(r.pr_auc_mean, r.pr_auc_std)} | "
                   f"{pm(r['recall@fpr0.01_mean'], r['recall@fpr0.01_std'])} | {f(r.recall_mean)} | {f(r.fpr_mean, 4)} |")
    psi = pd.read_csv(RES / "drift_psi.csv", index_col=0)
    out.append("\n## PSI đặc trưng của phishing (2026 so với train ≤ 2025)\n")
    out.append("| Đặc trưng | " + " | ".join(psi.columns) + " |\n|---|" + "---|" * len(psi.columns))
    for feat, r in psi.iterrows():
        out.append(f"| {feat} | " + " | ".join(("**" + f(v) + "**") if v > 0.25 else f(v) for v in r.values) + " |")

    ea = json.loads((RES / "error_analysis.json").read_text("utf-8"))
    out.append(f"\n## Phân tích lỗi M4 (seed đầu, ngưỡng {ea['threshold']:.4f}): FN={ea['n_fn']}, FP={ea['n_fp']}\n")
    out.append("| Nhóm tuổi (phishing) | n | recall |\n|---|---|---|")
    for r in ea["recall_by_age"]:
        out.append(f"| {r['age_bucket']} | {r['n']} | {f(r['recall'])} |")
    out.append("\n| Nhóm tuổi (benign) | n | FPR |\n|---|---|---|")
    for r in ea.get("benign_fpr_by_age", []):
        out.append(f"| {r['age_bucket']} | {r['n']} | {f(r['fpr'])} |")
    out.append("\n| TLD (phishing) | n | recall |\n|---|---|---|")
    for r in ea["recall_by_tld"][:12]:
        out.append(f"| {r['tld']} | {r['n']} | {f(r['recall'])} |")
    out.append("\n| Đặc trưng | mean abs SHAP |\n|---|---|")
    for k, v in list(ea["mean_abs_shap_top20"].items())[:15]:
        out.append(f"| {k} | {f(v)} |")

    mp = ROOT / "results" / "measurement" / "measurement.json"
    if mp.exists():
        m = json.loads(mp.read_text("utf-8"))
        out.append("\n## Đo lường (tái lập bài báo)\n```json")
        keep = {k: m[k] for k in ["url_level", "coverage", "age_at_first_report", "n_nrd", "comparison_with_paper"]}
        out.append(json.dumps(keep, ensure_ascii=False, indent=1))
        out.append("```")
    (RES / "tables.md").write_text("\n".join(out), encoding="utf-8")
    print("wrote", RES / "tables.md")


if __name__ == "__main__":
    sys.exit(main())
