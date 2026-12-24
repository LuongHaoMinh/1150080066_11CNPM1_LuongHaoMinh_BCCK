"""Tải dữ liệu (kèm manifest/checksum) và chuẩn bị tập tên miền có nhãn.

Nguồn:
  * PhishTank online-valid.json (nhãn phishing đã được cộng đồng xác minh, đang online)
  * Tranco top-1M (nguồn benign phổ biến; KHÔNG phải tên miền mới -> có thiên lệch tuổi miền,
    được phân tích bằng ablation).
"""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from .common import (get_logger, registered_domain, sha256_file, utcnow_iso, write_json,
                     split_domain)

log = get_logger(__name__)
UA = {"User-Agent": "nrdphish-academic-research/1.0 (course project; passive data only)"}


# ----------------------------------------------------------------------------- download
def _download(url: str, dest: Path, timeout: int = 300) -> tuple[bool, str]:
    try:
        r = requests.get(url, headers=UA, timeout=timeout)
    except requests.RequestException as e:
        return False, f"error: {e}"
    if r.status_code != 200 or len(r.content) < 1000:
        return False, f"http {r.status_code}, {len(r.content)} bytes"
    dest.write_bytes(r.content)
    return True, f"http 200, {len(r.content)} bytes"


def download_all(cfg: dict, force: bool = False) -> dict:
    raw: Path = cfg["paths"]["raw"]
    src = cfg["sources"]
    manifest_path = raw / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text("utf-8")) if manifest_path.exists() else {}

    def fetch(name: str, urls: list[str], fname: str):
        dest = raw / fname
        if dest.exists() and not force:
            log.info("%s đã có, bỏ qua tải (dùng --force để tải lại)", fname)
            if name not in manifest:
                manifest[name] = {"file": fname, "source_url": "unknown (local file)",
                                  "downloaded_at": utcnow_iso()}
        else:
            attempts = []
            for u in urls:
                ok, msg = _download(u, dest)
                attempts.append({"url": u, "result": msg})
                log.info("%s <- %s : %s", fname, u, msg)
                if ok:
                    manifest[name] = {"file": fname, "source_url": u, "downloaded_at": utcnow_iso(),
                                      "attempts": attempts}
                    break
            else:
                raise RuntimeError(f"Không tải được {name}: {attempts}")
        manifest[name]["sha256"] = sha256_file(dest)
        manifest[name]["bytes"] = dest.stat().st_size

    fetch("phishtank", [src["phishtank_official"], src["phishtank_mirror"]], "phishtank_online-valid.json")
    fetch("tranco", [src["tranco"]], "tranco_top-1m.csv.zip")
    fetch("iana_rdap_bootstrap", [src["iana_rdap_bootstrap"]], "iana_rdap_dns.json")
    # Bộ dữ liệu ngoài (yêu cầu "chạy trên nhiều tập dữ liệu")
    (raw / "external").mkdir(exist_ok=True)
    fetch("phiusiil", [src["phiusiil_uci"]], "external/phiusiil_data.csv")
    fetch("marques2021", [src["marques_mendeley"]], "external/marques_BenignAndMaliciousDataset.csv")
    manifest["phishtank"]["license"] = ("PhishTank data: free for research use, attribution to "
                                        "PhishTank/Cisco Talos required (see phishtank.org/developer_info.php)")
    manifest["tranco"]["license"] = "Tranco list: free for research, cite Le Pochat et al. NDSS 2019"
    manifest["phiusiil"].update({"license": "CC BY 4.0", "dataset_doi": "10.17632/shwpxscxy2.2",
                                 "paper_doi": "10.1016/j.cose.2023.103545",
                                 "note": "235.795 URL (134.850 legit, label=1; 100.945 phishing, label=0)"})
    manifest["marques2021"].update({"license": "CC BY 4.0", "dataset_doi": "10.17632/623sshkdrz.5",
                                    "paper_doi": "10.1016/j.dib.2021.107342",
                                    "note": "90.000 tên miền (50/50), cột Domain đã ẩn danh, 32 đặc trưng tính sẵn"})
    write_json(manifest, manifest_path)
    return manifest


# ----------------------------------------------------------------------------- loading
def load_phishtank(raw: Path) -> pd.DataFrame:
    data = json.loads((raw / "phishtank_online-valid.json").read_text("utf-8"))
    rows = []
    for d in data:
        det = (d.get("details") or [{}])[0] or {}
        rows.append({
            "phish_id": d.get("phish_id"),
            "url": d.get("url"),
            "submission_time": d.get("submission_time"),
            "verification_time": d.get("verification_time"),
            "target": d.get("target"),
            "ip": det.get("ip_address"),
            "asn": det.get("announcing_network"),
            "country": det.get("country"),
        })
    df = pd.DataFrame(rows)
    df["submission_time"] = pd.to_datetime(df["submission_time"], utc=True, errors="coerce")
    df["verification_time"] = pd.to_datetime(df["verification_time"], utc=True, errors="coerce")
    return df


def load_tranco(raw: Path) -> pd.DataFrame:
    with zipfile.ZipFile(raw / "tranco_top-1m.csv.zip") as z:
        name = z.namelist()[0]
        df = pd.read_csv(io.BytesIO(z.read(name)), header=None, names=["rank", "domain"])
    df["domain"] = df["domain"].astype(str).str.lower().str.rstrip(".")
    return df


# ----------------------------------------------------------------------------- prepare
def prepare(cfg: dict) -> pd.DataFrame:
    raw, proc = cfg["paths"]["raw"], cfg["paths"]["processed"]
    pcfg = cfg["prepare"]
    rng = np.random.default_rng(cfg["seed"])
    stats: dict = {}

    pt = load_phishtank(raw)
    stats["phishtank_records"] = int(len(pt))
    stats["phishtank_duplicate_urls"] = int(pt["url"].duplicated().sum())
    pt = pt.drop_duplicates("url")
    stats["phishtank_missing_time"] = int(pt["submission_time"].isna().sum())
    pt = pt.dropna(subset=["submission_time"])
    pt = pt[pt["submission_time"] >= pd.Timestamp(pcfg["min_submission"], tz="UTC")]
    stats["phishtank_after_time_filter"] = int(len(pt))

    pt["domain"] = pt["url"].map(registered_domain)
    stats["phishtank_no_registered_domain(ip/invalid)"] = int(pt["domain"].isna().sum())
    pt = pt.dropna(subset=["domain"])

    tr = load_tranco(raw)
    tr["reg"] = tr["domain"].map(registered_domain)
    tr = tr.dropna(subset=["reg"]).drop_duplicates("reg")
    rank = dict(zip(tr["reg"], tr["rank"]))

    pt["tranco_rank"] = pt["domain"].map(rank)
    # Lưu bản ghi URL-level để phục vụ phần đo lường (tái lập bài báo)
    pt.to_parquet(proc / "phishtank_urls.parquet", index=False)

    # Phishing trên tên miền phổ biến (nền tảng hosting/website bị chiếm quyền) -> không phải NRD
    shared = pt["tranco_rank"].notna()
    stats["phish_urls_on_tranco_domains(shared/compromised)"] = int(shared.sum())
    stats["top_shared_platforms"] = pt.loc[shared, "domain"].value_counts().head(15).to_dict()
    cand = pt[~shared]

    g = cand.sort_values("submission_time").groupby("domain", as_index=False).agg(
        obs_time=("submission_time", "first"),
        last_seen=("submission_time", "last"),
        n_urls=("url", "size"),
        target=("target", "first"),
        asn=("asn", "first"),
        country=("country", "first"),
        ip=("ip", "first"),
    )
    g["label"] = 1
    g["source"] = "phishtank"
    g["tranco_rank"] = np.nan
    stats["phish_unique_registered_domains"] = int(len(g))

    # Benign: Tranco, bỏ top-N (dùng làm danh sách thương hiệu) và bỏ tên miền từng xuất hiện trong PhishTank
    phish_all = set(pt["domain"])
    ben = tr[(tr["rank"] >= pcfg["benign_rank_min"]) & (~tr["reg"].isin(phish_all))]
    n_ben = min(len(ben), int(pcfg["benign_ratio"] * len(g)))
    ben = ben.sample(n=n_ben, random_state=cfg["seed"])
    # Benign không có mốc thời gian thật -> gán thời điểm quan sát lấy mẫu từ phân phối thời gian của phishing
    # (để time-based split giữ nguyên tỉ lệ lớp; ghi rõ là giới hạn trong báo cáo).
    obs = rng.choice(g["obs_time"].dt.tz_convert(None).to_numpy(), size=n_ben, replace=True)
    bdf = pd.DataFrame({"domain": ben["reg"].values, "obs_time": pd.to_datetime(obs, utc=True),
                        "last_seen": pd.NaT, "n_urls": 0, "target": None, "asn": None,
                        "country": None, "ip": None, "label": 0, "source": "tranco",
                        "tranco_rank": ben["rank"].values})
    df = pd.concat([g, bdf], ignore_index=True)
    df["obs_time"] = pd.to_datetime(df["obs_time"], utc=True)
    df["last_seen"] = pd.to_datetime(df["last_seen"], utc=True)

    # Kiểm tra rò rỉ / trùng lặp
    assert not df["domain"].duplicated().any(), "trùng tên miền giữa các lớp"
    stats["dataset_rows"] = int(len(df))
    stats["dataset_pos"] = int(df["label"].sum())
    stats["dataset_neg"] = int((df["label"] == 0).sum())
    stats["phish_time_range"] = [str(g["obs_time"].min()), str(g["obs_time"].max())]
    stats["phish_per_quarter"] = {str(k): int(v) for k, v in
                                  g.set_index("obs_time").resample("QS").size().items()}
    stats["tld_top_phish"] = g["domain"].map(lambda d: split_domain(d)[1]).value_counts().head(15).to_dict()
    stats["tld_top_benign"] = bdf["domain"].map(lambda d: split_domain(d)[1]).value_counts().head(15).to_dict()
    stats["targets_top"] = g["target"].value_counts().head(15).to_dict()

    df = df.sort_values("obs_time").reset_index(drop=True)
    df.to_parquet(proc / "domains.parquet", index=False)

    brands = tr[tr["rank"] < pcfg["brand_reference_top"] + 1]["reg"].map(lambda d: split_domain(d)[0])
    brands = sorted({b for b in brands if len(b) >= 4})
    (proc / "brand_reference.txt").write_text("\n".join(brands), encoding="utf-8")
    stats["brand_reference_size"] = len(brands)
    write_json(stats, cfg["paths"]["results"] / "data_stats.json")
    log.info("Đã chuẩn bị %d tên miền (%d phishing, %d benign)", len(df), stats["dataset_pos"],
             stats["dataset_neg"])
    return df
