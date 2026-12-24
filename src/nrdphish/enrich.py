"""Làm giàu tên miền bằng DNS và RDAP.

Nguyên tắc an toàn/đạo đức: chỉ truy vấn THỤ ĐỘNG (DNS qua resolver hệ thống, RDAP công khai
của registry). Không truy cập HTTP tới website phishing, không quét cổng.
Kết quả được cache dạng JSONL để chạy lại không phải truy vấn lại (tái lập + tôn trọng rate limit).
"""
from __future__ import annotations

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import dns.exception
import dns.resolver
import requests

from .common import get_logger, split_domain

log = get_logger(__name__)
UA = {"User-Agent": "nrdphish-academic-research/1.0 (course project; passive RDAP lookups)",
      "Accept": "application/rdap+json"}

_lock = threading.Lock()
_tls = threading.local()


def _http_get(url: str, timeout: float):
    """GET qua requests.Session riêng mỗi luồng: tái sử dụng kết nối TLS (keep-alive) ->
    không phải bắt tay TLS và nạp lại kho CA cho mỗi truy vấn (rất tốn CPU), nhẹ tải cho registry."""
    s = getattr(_tls, "session", None)
    if s is None:
        s = _tls.session = requests.Session()
        s.headers.update(UA)
    return s.get(url, timeout=timeout, allow_redirects=True)


class JsonlCache:
    def __init__(self, path: Path):
        self.path = path
        self.data: dict[str, dict] = {}
        if path.exists():
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        o = json.loads(line)
                        self.data[o["domain"]] = o
                    except (json.JSONDecodeError, KeyError):
                        continue

    def __contains__(self, k):
        return k in self.data

    def put(self, rec: dict):
        with _lock:
            self.data[rec["domain"]] = rec
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")


# ----------------------------------------------------------------------------- DNS
def dns_lookup(domain: str, timeout: float = 3.0, resolver: Optional[dns.resolver.Resolver] = None) -> dict:
    r = resolver or dns.resolver.Resolver()
    r.lifetime = timeout
    out: dict = {"domain": domain, "queried_at": datetime.now(timezone.utc).isoformat()}

    def q(name, rtype):
        try:
            ans = r.resolve(name, rtype)
            return "ok", [a.to_text() for a in ans], ans.rrset.ttl
        except dns.resolver.NXDOMAIN:
            return "nxdomain", [], None
        except dns.resolver.NoAnswer:
            return "noanswer", [], None
        except dns.resolver.NoNameservers:
            return "servfail", [], None
        except (dns.exception.Timeout, dns.resolver.LifetimeTimeout):
            return "timeout", [], None
        except Exception as e:  # noqa: BLE001
            return f"error:{type(e).__name__}", [], None

    for rtype in ("A", "AAAA", "NS", "MX", "TXT"):
        st, vals, ttl = q(domain, rtype)
        out[f"{rtype}_status"], out[rtype], out[f"{rtype}_ttl"] = st, vals[:20], ttl
        if rtype == "A" and st == "nxdomain":
            for t in ("AAAA", "NS", "MX", "TXT"):
                out[f"{t}_status"], out[t], out[f"{t}_ttl"] = "nxdomain", [], None
            break
    st, vals, _ = q("_dmarc." + domain, "TXT") if out["A_status"] != "nxdomain" else ("nxdomain", [], None)
    out["DMARC_status"], out["DMARC"] = st, vals[:3]
    return out


def enrich_dns(domains: list[str], cache_path: Path, workers: int = 32, timeout: float = 3.0) -> JsonlCache:
    cache = JsonlCache(cache_path)
    todo = [d for d in domains if d not in cache]
    log.info("DNS: %d trong cache, %d cần truy vấn", len(domains) - len(todo), len(todo))
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(dns_lookup, d, timeout): d for d in todo}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                cache.put(f.result())
            except Exception as e:  # noqa: BLE001
                cache.put({"domain": futs[f], "error": str(e)})
            if i % 500 == 0:
                log.info("DNS %d/%d (%.1fs)", i, len(todo), time.time() - t0)
    return cache


# ----------------------------------------------------------------------------- RDAP
def load_bootstrap(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text("utf-8"))
    m = {}
    for tlds, urls in data["services"]:
        url = next((u for u in urls if u.startswith("https")), urls[0])
        for t in tlds:
            m[t.lower()] = url if url.endswith("/") else url + "/"
    return m


class HostThrottle:
    """Giãn cách request theo từng máy chủ RDAP (rate limit lịch sự)."""

    def __init__(self, min_interval: float):
        self.min_interval = min_interval
        self.next_ok: dict[str, float] = {}
        self.lock = threading.Lock()

    def wait(self, host: str):
        with self.lock:
            now = time.time()
            t = max(now, self.next_ok.get(host, 0.0))
            self.next_ok[host] = t + self.min_interval
        if t > now:
            time.sleep(t - now)


def _parse_date(s) -> Optional[str]:
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
    except ValueError:
        return None


def parse_rdap(domain: str, obj: dict) -> dict:
    """Trích trường cần thiết từ phản hồi RDAP (RFC 9083)."""
    ev = {}
    for e in obj.get("events", []) or []:
        a = (e.get("eventAction") or "").lower()
        if a and a not in ev:
            ev[a] = _parse_date(e.get("eventDate"))
    registrar, registrar_iana = None, None
    redacted = False
    for ent in obj.get("entities", []) or []:
        roles = [r.lower() for r in ent.get("roles", []) or []]
        if "registrar" in roles:
            for ident in ent.get("publicIds", []) or []:
                if "iana" in (ident.get("type") or "").lower():
                    registrar_iana = ident.get("identifier")
            vc = ent.get("vcardArray")
            if isinstance(vc, list) and len(vc) > 1:
                for item in vc[1]:
                    if item and item[0] == "fn":
                        registrar = str(item[3])
        txt = json.dumps(ent).lower()
        if "redacted" in txt or "privacy" in txt or "proxy" in txt:
            redacted = True
    if obj.get("redacted"):
        redacted = True
    return {
        "domain": domain,
        "rdap_status": "ok",
        "created": ev.get("registration"),
        "expires": ev.get("expiration"),
        "updated": ev.get("last changed"),
        "registrar": registrar,
        "registrar_iana": registrar_iana,
        "status": obj.get("status", []),
        "n_nameservers": len(obj.get("nameservers", []) or []),
        "redacted": redacted,
    }


MAX_BACKOFF = 60.0


def _rdap_url(domain: str, bootstrap: dict[str, str]) -> Optional[str]:
    _, suffix = split_domain(domain)
    base = bootstrap.get(suffix.split(".")[-1]) if suffix else None
    return f"{base}domain/{domain}" if base else None


def rdap_lookup(domain: str, bootstrap: dict[str, str], throttle: HostThrottle,
                timeout: int = 15, max_retry: int = 4) -> dict:
    url = _rdap_url(domain, bootstrap)
    if url is None:
        return {"domain": domain, "rdap_status": "no_rdap_server"}
    host = urlparse(url).netloc
    last = "unknown"
    for attempt in range(max_retry):
        throttle.wait(host)
        try:
            r = _http_get(url, timeout)
        except requests.RequestException as e:
            last = f"error:{type(e).__name__}"
            time.sleep(min(2.0 * (attempt + 1), MAX_BACKOFF))
            continue
        if r.status_code == 200:
            try:
                return parse_rdap(domain, r.json())
            except ValueError:
                return {"domain": domain, "rdap_status": "bad_json"}
        if r.status_code == 404:
            return {"domain": domain, "rdap_status": "not_found"}
        if r.status_code in (429, 500, 502, 503, 504):
            ra = r.headers.get("Retry-After")
            wait = float(ra) if ra and ra.isdigit() else 5.0 * (attempt + 1)
            last = f"http_{r.status_code}"
            # backoff cục bộ của luồng này, có giới hạn trên (không cộng dồn giữa các luồng)
            time.sleep(min(wait, MAX_BACKOFF))
            continue
        return {"domain": domain, "rdap_status": f"http_{r.status_code}"}
    return {"domain": domain, "rdap_status": last}


def enrich_rdap(domains: list[str], cache_path: Path, bootstrap_path: Path, workers: int = 6,
                min_interval: float = 0.35, timeout: int = 15, per_host: int = 3) -> JsonlCache:
    """Mỗi máy chủ RDAP có hàng đợi riêng với tối đa `per_host` luồng và giãn cách `min_interval`;
    các registry khác nhau chạy song song -> một registry chậm/429 không chặn các registry khác."""
    cache = JsonlCache(cache_path)
    retry = {d for d, o in cache.data.items()
             if str(o.get("rdap_status", "")).startswith(("http_429", "http_5", "error"))}
    todo = [d for d in domains if d not in cache or d in retry]
    log.info("RDAP: %d trong cache, %d cần truy vấn", len(domains) - len(todo), len(todo))
    bootstrap = load_bootstrap(bootstrap_path)
    throttle = HostThrottle(min_interval)
    by_host: dict[str, list[str]] = {}
    for d in todo:
        u = _rdap_url(d, bootstrap)
        by_host.setdefault(urlparse(u).netloc if u else "__none__", []).append(d)
    log.info("RDAP: %d máy chủ; lớn nhất: %s", len(by_host),
             sorted(((h, len(v)) for h, v in by_host.items()), key=lambda x: -x[1])[:5])
    chunks = []
    for h, ds in by_host.items():
        k = 1 if h == "__none__" else min(per_host, max(1, len(ds) // 20))
        chunks += [ds[i::k] for i in range(k)]
    done = [0]
    t0 = time.time()

    def work(ds):
        for d in ds:
            try:
                cache.put(rdap_lookup(d, bootstrap, throttle, timeout))
            except Exception as e:  # noqa: BLE001
                cache.put({"domain": d, "rdap_status": f"error:{e}"})
            with _lock:
                done[0] += 1
                if done[0] % 250 == 0:
                    log.info("RDAP %d/%d (%.1fs)", done[0], len(todo), time.time() - t0)

    with ThreadPoolExecutor(max(workers, 1) * 4) as ex:
        list(ex.map(work, chunks))
    return cache
