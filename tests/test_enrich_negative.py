"""Negative/integration tests cho RDAP client và cache - KHÔNG gọi mạng (mock requests)."""
import json

from nrdphish import enrich


class Resp:
    def __init__(self, code, body=None, headers=None):
        self.status_code, self._b, self.headers = code, body, headers or {}

    def json(self):
        if isinstance(self._b, Exception):
            raise self._b
        return self._b


BOOT = {"com": "https://rdap.example/com/v1/", "top": "https://rdap.example/top/"}


def run(monkeypatch, responses, domain="evil-login.com"):
    seq = iter(responses)
    monkeypatch.setattr(enrich, "_http_get", lambda *a, **k: next(seq))
    monkeypatch.setattr(enrich.time, "sleep", lambda s: None)
    return enrich.rdap_lookup(domain, BOOT, enrich.HostThrottle(0.0), max_retry=3)


def test_rdap_404(monkeypatch):
    assert run(monkeypatch, [Resp(404)])["rdap_status"] == "not_found"


def test_rdap_retry_then_ok(monkeypatch):
    r = run(monkeypatch, [Resp(429, headers={"Retry-After": "1"}), Resp(200, {"events": []})])
    assert r["rdap_status"] == "ok"


def test_rdap_gives_up_after_retries(monkeypatch):
    assert run(monkeypatch, [Resp(503), Resp(503), Resp(503)])["rdap_status"] == "http_503"


def test_rdap_bad_json(monkeypatch):
    assert run(monkeypatch, [Resp(200, ValueError("x"))])["rdap_status"] == "bad_json"


def test_rdap_no_server_for_tld(monkeypatch):
    assert run(monkeypatch, [], domain="example.zz")["rdap_status"] == "no_rdap_server"


def test_cache_roundtrip_and_corrupt_line(tmp_path):
    p = tmp_path / "c.jsonl"
    c = enrich.JsonlCache(p)
    c.put({"domain": "a.com", "x": 1})
    with open(p, "a") as f:
        f.write("{corrupt json\n")
    c2 = enrich.JsonlCache(p)
    assert "a.com" in c2 and c2.data["a.com"]["x"] == 1 and len(c2.data) == 1


def test_bootstrap_parse(tmp_path):
    p = tmp_path / "dns.json"
    p.write_text(json.dumps({"services": [[["com", "net"], ["http://x/", "https://rdap.v/"]],
                                          [["top"], ["https://rdap.top/v1"]]]}))
    m = enrich.load_bootstrap(p)
    assert m["com"] == "https://rdap.v/" and m["top"] == "https://rdap.top/v1/"
