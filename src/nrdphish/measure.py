"""Phần TÁI LẬP CÓ CHỌN LỌC bài báo Agarwal & Vasek (2026), "Examining newly registered
phishing domains at scale", Journal of Cybersecurity, DOI 10.1093/cybsec/tyag020.

Bài báo dùng feed FQDN độc hại của Cyber Defence Alliance (07/2023-05/2024) + WHOIS, dig, crt.sh,
Spamhaus pDNS. Ở đây ta tái lập các phép đo có thể làm được với dữ liệu công khai
(PhishTank + RDAP + DNS): tỉ lệ NRD, phân bố TLD, registrar, tỉ lệ phân giải, Cloudflare, ASN,
thương hiệu bị giả mạo, và khoảng cách đăng ký -> bị báo cáo.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .common import get_logger, write_json  # noqa: E402
from .enrich import JsonlCache  # noqa: E402
from .features import dns_features, rdap_features  # noqa: E402

log = get_logger("nrdphish.measure")

# Số liệu của bài báo (lấy từ phần tóm tắt/giới thiệu; chưa đối chiếu được toàn văn -> ghi chú trong báo cáo)
PAPER = {
    "n_domains": 15126,
    "tld_com_share": 0.552,
    "tld_top_share": 0.073,
    "resolves_share": 0.683,
    "cloudflare_share_of_resolved": 0.26,
    "previously_registered_share": 0.257,
    "tls_share": 0.793,
    "lifetime_median_days": 1.0,
    "lifetime_mean_days": 8.6,
    "top_registrars": ["NameSilo", "NiceNIC"],
    "top_asn": "AS200593 (Prospero OOO)",
}


def _share(x) -> float:
    x = pd.Series(x).dropna()
    return float(x.mean()) if len(x) else float("nan")


def run_measurement(cfg) -> dict:
    proc, interim, res = cfg["paths"]["processed"], cfg["paths"]["interim"], cfg["paths"]["results"]
    out = res / "measurement"
    out.mkdir(parents=True, exist_ok=True)
    urls = pd.read_parquet(proc / "phishtank_urls.parquet")
    dom = pd.read_parquet(proc / "domains.parquet")
    dns = JsonlCache(interim / "dns_cache.jsonl").data
    rdap = JsonlCache(interim / "rdap_cache.jsonl").data
    nrd_days = cfg["labels"]["nrd_days"]

    m: dict = {"paper_reference": PAPER}
    # 1) URL-level: hosting dùng chung / site bị chiếm quyền vs tên miền tự đăng ký
    shared = urls["tranco_rank"].notna()
    m["url_level"] = {"n_urls": int(len(urls)), "share_on_popular_domains(Tranco)": float(shared.mean()),
                      "share_on_self_registered_candidates": float((~shared).mean())}

    ph = dom[dom.label == 1].copy()
    rf = pd.DataFrame([rdap_features(rdap.get(d), t) for d, t in zip(ph.domain, ph.obs_time)], index=ph.index)
    df_ = pd.DataFrame([dns_features(dns.get(d)) for d in ph.domain], index=ph.index)
    ph = pd.concat([ph, rf, df_], axis=1)
    ph["tld"] = ph.domain.str.split(".", n=1).str[1]
    ph["created"] = pd.to_datetime(ph.domain.map(lambda d: (rdap.get(d) or {}).get("created")), utc=True, errors="coerce")
    with_rdap = ph[ph.rdap_ok == 1]
    m["coverage"] = {"phish_domains": int(len(ph)), "rdap_ok": int(len(with_rdap)),
                     "rdap_status_counts": pd.Series([(rdap.get(d) or {}).get("rdap_status", "missing")
                                                      for d in ph.domain]).value_counts().to_dict(),
                     "dns_ok": int((ph.dns_ok == 1).sum())}

    # 2) Tuổi miền tại lần báo cáo đầu tiên (time-to-report) và tỉ lệ NRD
    age = with_rdap["age_days"]
    m["age_at_first_report"] = {
        "n_known": int(age.notna().sum()),
        "median_days": float(age.median()), "mean_days": float(age.mean()),
        "p25_days": float(age.quantile(.25)), "p75_days": float(age.quantile(.75)),
        **{f"share_le_{k}d": float((age <= k).sum() / age.notna().sum()) for k in [7, 30, 90, 365]},
        "share_created_after_report(re-registered)": float(with_rdap["reregistered_after_obs"].mean()),
        "share_reg_term_le_1y": float((with_rdap["reg_term_days"] <= 366).mean()),
    }
    nrd = with_rdap[with_rdap.age_days <= nrd_days]
    m["nrd_definition"] = f"tạo <= {nrd_days} ngày trước lần đầu bị báo cáo trên PhishTank"
    m["n_nrd"] = int(len(nrd))

    def profile(g: pd.DataFrame) -> dict:
        resolved = g[g.a_resolves == 1]
        return {
            "n": int(len(g)),
            "tld_top10": g.tld.value_counts(normalize=True).head(10).round(4).to_dict(),
            "tld_com_share": float((g.tld == "com").mean()),
            "tld_top_share": float((g.tld == "top").mean()),
            "registrar_top10": g.registrar.value_counts(normalize=True).head(10).round(4).to_dict(),
            "resolves_share(now)": _share(g.a_resolves),
            "nxdomain_share(now)": _share(g.dns_nxdomain),
            "cloudflare_share_of_resolved(ip_or_ns)": float(((resolved.ip_cloudflare == 1) | (resolved.ns_cloudflare == 1)).mean()) if len(resolved) else float("nan"),
            "ns_provider_top10": g.ns_provider.value_counts(normalize=True).head(10).round(4).to_dict(),
            "asn_top10(phishtank)": g.asn.value_counts(normalize=True).head(10).round(4).to_dict(),
            "country_top10(phishtank)": g.country.value_counts(normalize=True).head(10).round(4).to_dict(),
            "target_top10": g.target.value_counts(normalize=True).head(10).round(4).to_dict(),
            "has_mx_share": _share(g.has_mx), "redacted_share": _share(g.redacted),
            "reg_term_le_1y_share": float((g.reg_term_days <= 366).mean()),
        }

    m["profile_nrd_phish"] = profile(nrd)
    m["profile_all_selfregistered_phish"] = profile(ph.assign(registrar=ph.registrar))
    old = with_rdap[with_rdap.age_days > 365]
    m["profile_old_phish(>1y,likely_compromised_or_aged)"] = profile(old)

    # 3) Chuỗi thời gian theo tháng: số NRD được đăng ký vs bị báo cáo
    monthly = pd.DataFrame({
        "reported_nrd": nrd.set_index("obs_time").resample("MS").size(),
        "reported_all": ph.set_index("obs_time").resample("MS").size(),
    }).fillna(0).astype(int)
    monthly.index = monthly.index.astype(str)
    m["monthly_counts"] = monthly.tail(24).to_dict("index")

    # 4) Bảng đối chiếu với bài báo
    nrdp, allp = m["profile_nrd_phish"], m["profile_all_selfregistered_phish"]
    cf_asn = lambda g: float((g.asn.astype(str) == "13335").mean())  # noqa: E731  Cloudflare AS13335 (PhishTank, lúc báo cáo)
    m["cloudflare_asn_at_report"] = {"nrd": cf_asn(nrd), "all_selfregistered": cf_asn(ph)}
    comp = [
        # (metric, paper, ours NRD<=30d [cần RDAP], ours mọi phishing tự đăng ký)
        ("Tỉ lệ .com", PAPER["tld_com_share"], nrdp["tld_com_share"], allp["tld_com_share"]),
        ("Tỉ lệ .top", PAPER["tld_top_share"], nrdp["tld_top_share"], allp["tld_top_share"]),
        ("Phân giải được IP (đo 30/11/2026)", PAPER["resolves_share"], nrdp["resolves_share(now)"],
         allp["resolves_share(now)"]),
        ("Cloudflare / đã phân giải (IP hoặc NS, đo lại)", PAPER["cloudflare_share_of_resolved"],
         nrdp["cloudflare_share_of_resolved(ip_or_ns)"], allp["cloudflare_share_of_resolved(ip_or_ns)"]),
        ("Cloudflare AS13335 lúc báo cáo (PhishTank)", PAPER["cloudflare_share_of_resolved"],
         m["cloudflare_asn_at_report"]["nrd"], m["cloudflare_asn_at_report"]["all_selfregistered"]),
        ("Đã từng đăng ký trước (paper) ~ tạo sau báo cáo (ours, cận dưới)", PAPER["previously_registered_share"],
         float("nan"), m["age_at_first_report"]["share_created_after_report(re-registered)"]),
    ]
    m["comparison_with_paper"] = [{"metric": a, "paper": b, "ours_nrd30": c, "ours_all_selfregistered": d}
                                  for a, b, c, d in comp]
    write_json(m, out / "measurement.json")
    pd.DataFrame(m["comparison_with_paper"]).to_csv(out / "comparison_with_paper.csv", index=False)

    # Hình
    a = age.dropna().clip(lower=0)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].hist(np.log10(a + 1), bins=40, color="#3b6ea8")
    ax[0].set_xticks(np.log10(np.array([1, 7, 30, 90, 365, 3650]) + 1)); ax[0].set_xticklabels(["1d", "7d", "30d", "90d", "1y", "10y"])
    ax[0].set_title("Tuổi miền lúc bị báo cáo lần đầu (phishing tự đăng ký)"); ax[0].set_ylabel("số tên miền")
    s = np.sort(a.values); ax[1].plot(s, np.arange(1, len(s) + 1) / len(s))
    ax[1].set_xscale("symlog"); ax[1].axvline(nrd_days, ls="--", c="gray"); ax[1].set_title("CDF tuổi miền (ngày)")
    ax[1].grid(alpha=.3); plt.tight_layout(); plt.savefig(out / "age_at_report.png", dpi=150); plt.close()

    t = pd.DataFrame({"NRD phishing (ours)": nrd.tld.value_counts(normalize=True).head(12)}).fillna(0)
    t.plot.bar(figsize=(8, 3.5), legend=True); plt.ylabel("tỉ lệ"); plt.title("TLD của NRD phishing")
    plt.tight_layout(); plt.savefig(out / "tld_nrd.png", dpi=150); plt.close()
    log.info("Measurement: %d phishing, %d có RDAP, NRD(<=%dd)=%d; median age=%.1f ngày",
             len(ph), len(with_rdap), nrd_days, len(nrd), age.median())
    return m
