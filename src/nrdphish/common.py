"""Tiện ích dùng chung: cấu hình, seed, log, chuẩn hoá tên miền."""
from __future__ import annotations

import hashlib
import json
import logging
import os
import platform
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]

_IPV4 = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")
_LABEL = re.compile(r"^(?!-)[a-z0-9-]{1,63}(?<!-)$")

_EXTRACTOR = None


def load_config(path: str | os.PathLike = ROOT / "configs" / "config.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for k, v in cfg["paths"].items():
        p = Path(v)
        cfg["paths"][k] = p if p.is_absolute() else ROOT / p
        cfg["paths"][k].mkdir(parents=True, exist_ok=True)
    return cfg


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)


def get_logger(name: str = "nrdphish", logfile: Optional[Path] = None) -> logging.Logger:
    log = logging.getLogger(name)
    try:  # console Windows mặc định cp1252 -> ép UTF-8 để in tiếng Việt
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    if not log.handlers:
        log.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        h = logging.StreamHandler(sys.stdout)
        h.setFormatter(fmt)
        log.addHandler(h)
    if logfile is not None:
        fh = logging.FileHandler(logfile, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        log.addHandler(fh)
    return log


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def environment_info() -> dict:
    import lightgbm, sklearn, pandas  # noqa: E401
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "numpy": np.__version__,
        "pandas": pandas.__version__,
        "sklearn": sklearn.__version__,
        "lightgbm": lightgbm.__version__,
    }


def _extractor():
    """tldextract dùng Public Suffix List đóng gói sẵn (không tải mạng) -> tái lập được.

    Chỉ dùng phần ICANN của PSL (bỏ private suffix như github.io) để tên miền của
    nền tảng hosting chung gom về tên miền của nền tảng, sau đó bị loại khỏi tập NRD.
    """
    global _EXTRACTOR
    if _EXTRACTOR is None:
        import tldextract
        _EXTRACTOR = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None,
                                           include_psl_private_domains=False)
    return _EXTRACTOR


def host_from_url(url: str) -> Optional[str]:
    """Lấy hostname từ URL, chuẩn hoá chữ thường, bỏ cổng, userinfo, dấu chấm cuối."""
    if not isinstance(url, str) or not url.strip():
        return None
    u = url.strip()
    if "://" not in u:
        u = "http://" + u
    rest = u.split("://", 1)[1]
    host = re.split(r"[/?#\\]", rest, maxsplit=1)[0]
    host = host.rsplit("@", 1)[-1]
    if host.startswith("["):          # IPv6 literal
        return None
    host = host.split(":", 1)[0].strip().rstrip(".").lower()
    if not host:
        return None
    try:
        host = host.encode("idna").decode("ascii")  # IDN -> punycode
    except UnicodeError:
        return None
    return host


def registered_domain(host_or_url: str) -> Optional[str]:
    """eTLD+1 (tên miền được đăng ký). Trả None với IP, tên không hợp lệ, hoặc không có suffix."""
    host = host_from_url(host_or_url)
    if host is None or _IPV4.match(host):
        return None
    labels = host.split(".")
    if any(not _LABEL.match(l) for l in labels):
        return None
    r = _extractor()(host)
    if not r.suffix or not r.domain:
        return None
    return f"{r.domain}.{r.suffix}"


def split_domain(domain: str) -> tuple[str, str]:
    """('paypal-login', 'top') cho 'paypal-login.top'."""
    r = _extractor()(domain)
    return r.domain, r.suffix


def write_json(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)
