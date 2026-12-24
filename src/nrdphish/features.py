"""Trích xuất đặc trưng: lexical (tên miền), DNS và RDAP (tuổi miền).

Mọi đặc trưng lexical được tính trên TÊN MIỀN ĐĂNG KÝ (eTLD+1), không dùng subdomain/path,
vì danh sách benign (Tranco) chỉ chứa eTLD+1 -> dùng subdomain sẽ gây rò rỉ nhãn (shortcut).
"""
from __future__ import annotations

import ipaddress
import math
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

import numpy as np
import pandas as pd
from rapidfuzz.distance import Levenshtein
from rapidfuzz import process

from .common import split_domain

VOWELS = set("aeiou")
# Từ khoá thường gặp trong tên miền phishing (độ dài >= 4 để tránh khớp ngẫu nhiên)
SUSPICIOUS_KW = [
    "login", "logon", "signin", "secure", "verify", "verification", "account", "update", "support",
    "wallet", "auth", "bank", "banking", "service", "confirm", "billing", "recover", "recovery",
    "unlock", "refund", "payment", "delivery", "track", "tracking", "parcel", "official", "online",
    "customer", "help", "alert", "claim", "reward", "bonus", "gift", "promo", "invoice", "webmail",
    "portal", "access", "session", "token", "airdrop", "connect", "validate", "security", "notice",
    "shipping", "post", "toll", "tax", "rebate", "id-", "-id", "app-", "-app",
]
# Một số thương hiệu hay bị giả mạo (bổ sung cho danh sách tham chiếu từ Tranco top-1000)
EXTRA_BRANDS = [
    "paypal", "apple", "icloud", "microsoft", "office", "outlook", "netflix", "amazon", "allegro",
    "facebook", "instagram", "whatsapp", "telegram", "binance", "coinbase", "metamask", "trustwallet",
    "ledger", "docusign", "dhl", "fedex", "usps", "royalmail", "evri", "irs", "hmrc", "bradesco",
    "itau", "santander", "chase", "wellsfargo", "citibank", "hsbc", "barclays", "lloyds", "natwest",
    "revolut", "steam", "roblox", "adobe", "dropbox", "linkedin", "yahoo", "google", "gmail",
    "americanexpress", "amex", "mastercard", "visa", "ebay", "walmart", "shein", "temu", "rbc",
    "interac", "sumitomo", "smbc", "rakuten", "aeon", "mercari", "sagawa", "yamato", "orange",
    "laposte", "ameli", "ups", "evri", "inpost", "olx", "vinted", "booking", "airbnb", "uber",
]

CLOUDFLARE_V4 = [ipaddress.ip_network(n) for n in (
    "173.245.48.0/20", "103.21.244.0/22", "103.22.200.0/22", "103.31.4.0/22", "141.101.64.0/18",
    "108.162.192.0/18", "190.93.240.0/20", "188.114.96.0/20", "197.234.240.0/22", "198.41.128.0/17",
    "162.158.0.0/15", "104.16.0.0/13", "104.24.0.0/14", "172.64.0.0/13", "131.0.72.0/22")]


# ----------------------------------------------------------------------------- lexical
def shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    c = Counter(s)
    n = len(s)
    return -sum(v / n * math.log2(v / n) for v in c.values())


def _max_run(s: str, pred) -> int:
    best = cur = 0
    for ch in s:
        cur = cur + 1 if pred(ch) else 0
        best = max(best, cur)
    return best


def load_brands(path: Optional[Path]) -> list[str]:
    brands = set(EXTRA_BRANDS)
    if path is not None and Path(path).exists():
        brands |= {b.strip() for b in Path(path).read_text("utf-8").splitlines() if len(b.strip()) >= 4}
    return sorted(brands)


def lexical_features(domain: str, brands: list[str]) -> dict:
    sld, suffix = split_domain(domain)
    s = sld.lower()
    letters = [c for c in s if c.isalpha()]
    n = max(len(s), 1)
    is_puny = s.startswith("xn--") or any(p.startswith("xn--") for p in suffix.split("."))
    tokens = [t for t in re.split(r"[-0-9]+", s) if t]
    kw_hits = sum(1 for k in SUSPICIOUS_KW if k in s)

    # Tương tự thương hiệu (typosquatting/combosquatting)
    contains_brand = [b for b in brands if len(b) >= 4 and b in s and b != s]
    if brands:
        best = process.extractOne(s, brands, scorer=Levenshtein.distance)
        min_dist, nearest = best[1], best[0]
    else:
        min_dist, nearest = len(s), ""
    return {
        "sld_len": len(s),
        "suffix_len": len(suffix),
        "n_suffix_labels": suffix.count(".") + 1 if suffix else 0,
        "n_digits": sum(c.isdigit() for c in s),
        "digit_ratio": sum(c.isdigit() for c in s) / n,
        "n_hyphens": s.count("-"),
        "vowel_ratio": sum(c in VOWELS for c in letters) / max(len(letters), 1),
        "max_consonant_run": _max_run(s, lambda c: c.isalpha() and c not in VOWELS),
        "max_digit_run": _max_run(s, str.isdigit),
        "max_repeat_run": max((len(m.group(0)) for m in re.finditer(r"(.)\1*", s)), default=0),
        "entropy": shannon_entropy(s),
        "unique_char_ratio": len(set(s)) / n,
        "n_tokens": len(tokens),
        "max_token_len": max((len(t) for t in tokens), default=0),
        "letter_digit_transitions": sum(1 for a, b in zip(s, s[1:]) if a.isdigit() != b.isdigit()),
        "is_punycode": int(is_puny),
        "is_cctld": int(len(suffix.split(".")[-1]) == 2),
        "kw_hits": kw_hits,
        # đặc trưng thương hiệu (biến thể cải tiến)
        "brand_contained": int(bool(contains_brand)),
        "brand_contained_len": max((len(b) for b in contains_brand), default=0),
        "brand_min_lev": min_dist,
        "brand_min_lev_norm": min_dist / max(len(s), len(nearest), 1),
        "brand_typo": int(0 < min_dist <= 2 and len(s) >= 5),
        "brand_and_kw": int(bool(contains_brand) and kw_hits > 0),
        "tld": suffix,
    }


BRAND_FEATURES = ["brand_contained", "brand_contained_len", "brand_min_lev", "brand_min_lev_norm",
                  "brand_typo", "brand_and_kw"]


def lexical_frame(domains: Iterable[str], brands: list[str]) -> pd.DataFrame:
    return pd.DataFrame([lexical_features(d, brands) for d in domains])


# ----------------------------------------------------------------------------- DNS
def _provider(hostnames: list[str]) -> Optional[str]:
    """Nhà cung cấp NS/MX = 2 nhãn cuối của bản ghi đầu tiên (vd ns1.cloudflare.com. -> cloudflare.com)."""
    if not hostnames:
        return None
    h = sorted(hostnames)[0].split()[-1].rstrip(".").lower()
    parts = h.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else h


def _is_cloudflare(ip: str) -> bool:
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return a.version == 4 and any(a in n for n in CLOUDFLARE_V4)


def dns_features(rec: Optional[dict]) -> dict:
    if not rec or "A_status" not in rec:
        return {"dns_ok": 0}
    a = rec.get("A") or []
    txt = " ".join(rec.get("TXT") or []).lower()
    ns_prov = _provider(rec.get("NS") or [])
    return {
        "dns_ok": 1,
        "dns_nxdomain": int(rec.get("A_status") == "nxdomain"),
        "dns_servfail": int(rec.get("A_status") in ("servfail", "timeout")),
        "a_resolves": int(len(a) > 0),
        "n_a": len(a),
        "n_aaaa": len(rec.get("AAAA") or []),
        "n_ns": len(rec.get("NS") or []),
        "n_mx": len(rec.get("MX") or []),
        "has_mx": int(len(rec.get("MX") or []) > 0),
        "n_txt": len(rec.get("TXT") or []),
        "has_spf": int("v=spf1" in txt),
        "has_dmarc": int(any("v=dmarc1" in t.lower() for t in rec.get("DMARC") or [])),
        "has_site_verification": int("verification" in txt),
        "a_ttl": rec.get("A_ttl") if rec.get("A_ttl") is not None else np.nan,
        "ns_ttl": rec.get("NS_ttl") if rec.get("NS_ttl") is not None else np.nan,
        "ip_cloudflare": int(any(_is_cloudflare(ip) for ip in a)),
        "ns_cloudflare": int(ns_prov == "cloudflare.com"),
        "n_slash24": len({".".join(ip.split(".")[:3]) for ip in a}),
        "ns_provider": ns_prov,
        "mx_provider": _provider(rec.get("MX") or []),
    }


# ----------------------------------------------------------------------------- RDAP
def _ts(s) -> Optional[pd.Timestamp]:
    if not s:
        return None
    try:
        return pd.Timestamp(s).tz_convert("UTC") if pd.Timestamp(s).tzinfo else pd.Timestamp(s, tz="UTC")
    except (ValueError, TypeError):
        return None


def rdap_features(rec: Optional[dict], obs_time: pd.Timestamp) -> dict:
    if not rec or rec.get("rdap_status") != "ok":
        return {"rdap_ok": 0, "rdap_not_found": int(bool(rec) and rec.get("rdap_status") == "not_found")}
    created, expires = _ts(rec.get("created")), _ts(rec.get("expires"))
    age = (obs_time - created).total_seconds() / 86400 if created is not None else np.nan
    reregistered = int(created is not None and age < -1)   # tạo SAU thời điểm bị báo cáo -> đã đăng ký lại
    status = [s.lower() for s in rec.get("status") or []]
    return {
        "rdap_ok": 1,
        "rdap_not_found": 0,
        # tuổi miền tại thời điểm quan sát (point-in-time); nếu đăng ký lại sau đó -> không biết tuổi thật
        "age_days": age if (created is not None and age >= -1) else np.nan,
        "reregistered_after_obs": reregistered,
        "reg_term_days": (expires - created).total_seconds() / 86400 if created is not None and expires is not None else np.nan,
        "n_status": len(status),
        "client_transfer_prohibited": int(any("client transfer prohibited" in s for s in status)),
        "server_hold": int(any("hold" in s for s in status)),
        # dấu vết bị gỡ/đình chỉ (xảy ra SAU khi bị báo cáo) -> chỉ dùng để lọc tập "miền còn sống"
        "takedown_status": int(any(k in s for s in status for k in TAKEDOWN_STATUS)),
        "redacted": int(bool(rec.get("redacted"))),
        "rdap_n_ns": rec.get("n_nameservers", 0),
        "registrar": (rec.get("registrar") or "").strip().lower()[:60] or None,
    }


TAKEDOWN_STATUS = ("hold", "inactive", "redemption", "pending delete", "pendingdelete")
SINKHOLE_NS = {"all-harmless.domains", "suspended-domain.com", "dns-parking.com"}

AGE_FEATURES = ["age_days", "reg_term_days"]
# Đặc trưng RDAP có tại thời điểm đăng ký (dùng được khi triển khai thật)
RDAP_STATIC = ["age_days", "reg_term_days", "registrar", "redacted", "client_transfer_prohibited", "rdap_n_ns"]
# Đặc trưng phản ánh hành động SAU báo cáo (gỡ miền, đình chỉ) hoặc artefact của cách lấy mẫu -> KHÔNG dùng
POST_REPORT = ["n_status", "server_hold", "takedown_status", "reregistered_after_obs", "rdap_not_found",
               "dns_nxdomain", "dns_servfail", "dns_ok", "rdap_ok"]
CATEGORICAL = ["tld", "ns_provider", "mx_provider", "registrar"]


def build_feature_table(df: pd.DataFrame, brands: list[str], dns_cache: Optional[dict] = None,
                        rdap_cache: Optional[dict] = None) -> pd.DataFrame:
    """Trả về bảng đặc trưng (một dòng/tên miền) theo đúng thứ tự df."""
    parts = [lexical_frame(df["domain"], brands)]
    if dns_cache is not None:
        parts.append(pd.DataFrame([dns_features(dns_cache.get(d)) for d in df["domain"]]))
    if rdap_cache is not None:
        parts.append(pd.DataFrame([rdap_features(rdap_cache.get(d), t)
                                   for d, t in zip(df["domain"], df["obs_time"])]))
    X = pd.concat([p.reset_index(drop=True) for p in parts], axis=1)
    return X


def feature_groups(columns: Iterable[str]) -> dict[str, list[str]]:
    cols = list(columns)
    lex = [c for c in cols if c in lexical_features("example.com", []).keys()]
    dns_cols = [c for c in cols if c in set(dns_features({"A_status": "ok"}).keys()) | {"dns_ok"}]
    rdap_cols = [c for c in cols if c in set(rdap_features({"rdap_status": "ok"}, pd.Timestamp.now(tz="UTC")).keys())
                 | {"rdap_ok", "rdap_not_found"}]
    return {"lex": lex,
            "dns": [c for c in dns_cols if c not in POST_REPORT],
            "rdap": [c for c in RDAP_STATIC if c in rdap_cols],
            "post_report": [c for c in POST_REPORT if c in cols]}


def is_live(X: pd.DataFrame) -> pd.Series:
    """Miền 'còn sống' tại lúc đo: có RDAP, không ở trạng thái hold/redemption/inactive, không NXDOMAIN,
    NS không trỏ về máy chủ sinkhole/đình chỉ. Dùng cho tập enriched_live (đặc trưng DNS)."""
    return ((X["rdap_ok"] == 1) & (X["takedown_status"] == 0) & (X["dns_nxdomain"] == 0)
            & (X["a_resolves"] == 1) & (~X["ns_provider"].isin(SINKHOLE_NS)))
