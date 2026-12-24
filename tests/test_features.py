import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from nrdphish.enrich import parse_rdap
from nrdphish.features import (dns_features, feature_groups, lexical_features, rdap_features,
                               shannon_entropy)

BRANDS = ["paypal", "google", "amazon"]
FIX = Path(__file__).parent / "fixtures" / "rdap_example.json"


def test_entropy():
    assert shannon_entropy("") == 0
    assert shannon_entropy("aaaa") == 0
    assert math.isclose(shannon_entropy("ab"), 1.0)


def test_lexical_basic():
    f = lexical_features("paypal-login-secure.com", BRANDS)
    assert f["n_hyphens"] == 2 and f["tld"] == "com"
    assert f["brand_contained"] == 1 and f["kw_hits"] >= 2 and f["brand_and_kw"] == 1


def test_lexical_typosquat():
    f = lexical_features("paypa1.com", BRANDS)
    assert f["brand_min_lev"] == 1 and f["brand_typo"] == 1 and f["brand_contained"] == 0


def test_exact_brand_is_not_contained():
    f = lexical_features("google.de", BRANDS)
    assert f["brand_contained"] == 0 and f["brand_min_lev"] == 0 and f["brand_typo"] == 0


def test_lexical_punycode_and_cctld():
    f = lexical_features("xn--pypal-4ve.co.uk", BRANDS)
    assert f["is_punycode"] == 1 and f["is_cctld"] == 1 and f["n_suffix_labels"] == 2


def test_dns_features_missing_and_nx():
    assert dns_features(None) == {"dns_ok": 0}
    f = dns_features({"A_status": "nxdomain", "A": [], "NS": [], "MX": [], "TXT": [], "DMARC": []})
    assert f["dns_nxdomain"] == 1 and f["a_resolves"] == 0


def test_dns_features_cloudflare():
    rec = {"A_status": "ok", "A": ["104.21.3.4", "172.67.1.1"], "A_ttl": 300,
           "NS": ["ada.ns.cloudflare.com.", "bob.ns.cloudflare.com."], "NS_ttl": 86400,
           "MX": [], "TXT": ['"v=spf1 -all"'], "DMARC": ['"v=DMARC1; p=reject"']}
    f = dns_features(rec)
    assert f["ip_cloudflare"] == 1 and f["ns_cloudflare"] == 1 and f["ns_provider"] == "cloudflare.com"
    assert f["has_spf"] == 1 and f["has_dmarc"] == 1 and f["n_slash24"] == 2


def test_rdap_parse_fixture():
    r = parse_rdap("example-login.com", json.loads(FIX.read_text()))
    assert r["registrar"] == "Example Registrar, LLC" and r["registrar_iana"] == "1234"
    assert r["created"].startswith("2026-10-01") and r["redacted"] and r["n_nameservers"] == 2


def test_rdap_features_point_in_time():
    r = parse_rdap("example-login.com", json.loads(FIX.read_text()))
    f = rdap_features(r, pd.Timestamp("2026-10-11T10:00:00Z"))
    assert abs(f["age_days"] - 10) < 1e-6 and f["reregistered_after_obs"] == 0
    assert 364 < f["reg_term_days"] < 367 and f["client_transfer_prohibited"] == 1


def test_rdap_features_reregistered_hides_age():
    r = parse_rdap("example-login.com", json.loads(FIX.read_text()))
    f = rdap_features(r, pd.Timestamp("2025-01-01T00:00:00Z"))   # báo cáo TRƯỚC ngày tạo hiện tại
    assert np.isnan(f["age_days"]) and f["reregistered_after_obs"] == 1


@pytest.mark.parametrize("rec", [None, {"rdap_status": "not_found"}, {"rdap_status": "http_429"}])
def test_rdap_features_failures(rec):
    assert rdap_features(rec, pd.Timestamp("2026-01-01", tz="UTC"))["rdap_ok"] == 0


def test_parse_rdap_garbage_does_not_crash():
    r = parse_rdap("x.com", {"events": [{"eventAction": "registration", "eventDate": "not-a-date"}],
                             "entities": [{"roles": ["registrar"], "vcardArray": "broken"}]})
    assert r["created"] is None and r["registrar"] is None


def test_feature_groups_disjoint_and_no_label_leak():
    cols = list(lexical_features("a.com", []).keys()) + list(dns_features({"A_status": "ok"}).keys()) + \
        list(rdap_features({"rdap_status": "ok"}, pd.Timestamp.now(tz="UTC")).keys()) + \
        ["label", "n_urls", "target", "tranco_rank", "source"]
    g = feature_groups(cols)
    allf = sum(g.values(), [])
    assert set(g["lex"]).isdisjoint(g["dns"]) and set(g["lex"]).isdisjoint(g["rdap"])
    assert "age_days" in g["rdap"] and "ns_provider" in g["dns"] and "tld" in g["lex"]
    model_feats = g["lex"] + g["dns"] + g["rdap"]
    for leak in ["label", "n_urls", "target", "tranco_rank", "source"]:
        assert leak not in allf
    # đặc trưng sau-báo-cáo (gỡ miền) không được lọt vào nhóm dùng cho mô hình
    for leak in ["server_hold", "n_status", "takedown_status", "reregistered_after_obs", "dns_nxdomain"]:
        assert leak not in model_feats and leak in g["post_report"]


def test_takedown_status_flag():
    r = {"rdap_status": "ok", "created": "2026-01-01T00:00:00+00:00", "status": ["client hold", "client transfer prohibited"]}
    f = rdap_features(r, pd.Timestamp("2026-02-01", tz="UTC"))
    assert f["takedown_status"] == 1 and f["client_transfer_prohibited"] == 1
    r["status"] = ["active", "add period"]
    assert rdap_features(r, pd.Timestamp("2026-02-01", tz="UTC"))["takedown_status"] == 0
