"""Bảng Markdown từ results/benchmark/latest -> results/benchmark/latest/tables.md (dùng cho báo cáo/slide)."""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "results" / "benchmark" / "latest"
OURS = "LightGBM (đề tài)"


def f(x, d=4):
    return "—" if pd.isna(x) else f"{x:.{d}f}".replace(".", ",")


def pm(m, s, d=4):
    return f"{f(m, d)} ± {f(s, d)}"


def main():
    raw = pd.read_csv(B / "results_raw.csv")
    st = json.loads((B / "stats_paired.json").read_text("utf-8"))
    leak = json.loads((B / "leakage_check.json").read_text("utf-8"))
    out = []
    for d, g in raw.groupby("dataset", sort=False):
        a = g.drop(columns=["dataset"]).groupby("model").agg(["mean", "std"])
        a = a.sort_values(("AUROC", "mean"), ascending=False)
        n_test, pos = int(g["n_test"].iloc[0]), g["pos_rate"].iloc[0]
        out.append(f"\n### {d} (n_test = {n_test:,}, tỉ lệ dương {pos:.3f}, {g.seed.nunique()} seed)\n".replace(",", "."))
        out.append("| Mô hình | VAL_ACC* | TEST_ACC@τ* | AUROC | AUPRC | Recall@FPR1% | ECE | τ* | Tham số |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for mdl, r in a.iterrows():
            name = f"**{mdl}**" if mdl == OURS else mdl
            out.append(f"| {name} | {pm(r[('VAL_ACC*','mean')], r[('VAL_ACC*','std')])} | "
                       f"{pm(r[('TEST_ACC','mean')], r[('TEST_ACC','std')])} | {pm(r[('AUROC','mean')], r[('AUROC','std')])} | "
                       f"{pm(r[('AUPRC','mean')], r[('AUPRC','std')])} | {f(r[('Recall@FPR1%','mean')], 3)} | "
                       f"{f(r[('ECE','mean')], 3)} | {f(r[('tau*','mean')], 3)} | {int(r[('params','mean')]):,} |".replace(",", "X").replace("X", "."))
        if d in st:
            out.append(f"\n**Kiểm định ghép cặp – {d}** (LightGBM − baseline, seed đầu, bootstrap 1.000 lần; McNemar ở τ*)\n")
            out.append("| Baseline | ΔAUROC [CI 95%] | p | ΔAUPRC [CI 95%] | p | ΔACC [CI 95%] | McNemar b/c | p |")
            out.append("|---|---|---|---|---|---|---|---|")
            for mdl, v in st[d].items():
                mc = v["mcnemar"]
                out.append(f"| {mdl} | {f(v['auroc']['delta'])} [{f(v['auroc']['lo'])}; {f(v['auroc']['hi'])}] | {v['auroc']['p']:.3g} | "
                           f"{f(v['auprc']['delta'])} [{f(v['auprc']['lo'])}; {f(v['auprc']['hi'])}] | {v['auprc']['p']:.3g} | "
                           f"{f(v['acc']['delta'])} [{f(v['acc']['lo'])}; {f(v['acc']['hi'])}] | "
                           f"{mc['ours_right_base_wrong']}/{mc['ours_wrong_base_right']} | {mc['p']:.3g} |")
        if "AUROC_clean" in g.columns and g["AUROC_clean"].notna().any():
            c = g.groupby("model")[["AUROC", "AUROC_clean", "AUPRC", "AUPRC_clean", "Recall@FPR1%", "Recall@FPR1%_clean"]].mean()
            c = c.sort_values("AUROC_clean", ascending=False)
            out.append(f"\n**Test đầy đủ và test sạch cụm – {d}** (n sạch = {int(g['n_test_clean'].iloc[0])}, "
                       f"tỉ lệ dương sạch {g['pos_rate_clean'].iloc[0]:.3f})\n")
            out.append("| Mô hình | AUROC | AUROC sạch | AUPRC | AUPRC sạch | R@FPR1% | R@FPR1% sạch |\n|---|---|---|---|---|---|---|")
            for mdl, r in c.iterrows():
                out.append(f"| {mdl} | {f(r.AUROC)} | {f(r.AUROC_clean)} | {f(r.AUPRC)} | {f(r.AUPRC_clean)} | "
                           f"{f(r['Recall@FPR1%'], 3)} | {f(r['Recall@FPR1%_clean'], 3)} |")
    out.append("\n### Kiểm tra rò rỉ\n```json\n" + json.dumps(leak, ensure_ascii=False, indent=1) + "\n```")
    xd = pd.DataFrame(json.loads((B / "cross_dataset.json").read_text("utf-8")))
    out.append("\n### Chéo tập\n| Train | Test | Mô hình | n | AUROC | AUPRC |\n|---|---|---|---|---|---|")
    for r in xd.itertuples():
        out.append(f"| {r.train} | {r.test} | {r.model} | {r.n_test} | {f(r.AUROC)} | {f(r.AUPRC)} |")
    (B / "tables.md").write_text("\n".join(out), encoding="utf-8")
    print("wrote", B / "tables.md")


if __name__ == "__main__":
    sys.exit(main())
