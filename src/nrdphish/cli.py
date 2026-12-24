"""Giao diện dòng lệnh: python -m nrdphish.cli <bước>

Các bước: download | prepare | enrich | measure | train | drift | all
"""
from __future__ import annotations

import argparse
import sys

import pandas as pd

from .common import get_logger, load_config, set_seed

log = get_logger("nrdphish.cli")


def step_download(cfg, args):
    from .data import download_all
    download_all(cfg, force=args.force)


def step_prepare(cfg, args):
    from .data import prepare
    prepare(cfg)


def select_enrich_sample(cfg) -> pd.DataFrame:
    """Chọn tập làm giàu (tất định theo seed):
      pool A : toàn bộ phishing + n_benign benign lấy từ domains.parquet;
      pool B : benign còn lại của domains.parquet thuộc TLD có RDAP;
      pool C : benign bổ sung từ Tranco (TLD có RDAP) để tập làm giàu đạt tỉ lệ benign:phishing = benign_ratio
               trên các TLD có RDAP (ccTLD không có RDAP bị loại khi huấn luyện, xem experiments.load_tables).
    """
    import numpy as np
    from .common import registered_domain, split_domain
    from .data import load_tranco
    from .enrich import load_bootstrap

    proc, raw = cfg["paths"]["processed"], cfg["paths"]["raw"]
    path = proc / "enrich_sample.parquet"
    if path.exists():
        return pd.read_parquet(path)
    df = pd.read_parquet(proc / "domains.parquet")
    e, seed = cfg["enrich"], cfg["seed"]
    boot = load_bootstrap(raw / "iana_rdap_dns.json")
    eligible = lambda d: split_domain(d)[1].split(".")[-1] in boot  # noqa: E731
    pos, neg = df[df.label == 1], df[df.label == 0]
    A_pos = pos.sample(n=min(e["n_phish"], len(pos)), random_state=seed)
    A_neg = neg.sample(n=min(e["n_benign"], len(neg)), random_state=seed)
    s = pd.concat([A_pos, A_neg]).assign(pool="A")
    target = int(cfg["prepare"]["benign_ratio"] * A_pos["domain"].map(eligible).sum())
    have = int(A_neg["domain"].map(eligible).sum())
    B = neg[~neg.domain.isin(A_neg.domain)]
    B = B[B.domain.map(eligible)].sample(frac=1.0, random_state=seed).head(max(target - have, 0))
    s = pd.concat([s, B.assign(pool="B")])
    need = target - have - len(B)
    if need > 0:
        tr = load_tranco(raw)
        tr = tr[tr["rank"] >= cfg["prepare"]["benign_rank_min"]].sample(frac=1.0, random_state=seed + 1)
        phish_all = set(pd.read_parquet(proc / "phishtank_urls.parquet")["domain"])
        taken = set(df.domain)
        rng = np.random.default_rng(seed + 1)
        extra = []
        for rank, d in zip(tr["rank"], tr["domain"]):
            r = registered_domain(d)
            if r and r not in phish_all and r not in taken and eligible(r):
                taken.add(r)
                extra.append((r, rank))
                if len(extra) >= need:
                    break
        obs = rng.choice(pos["obs_time"].dt.tz_convert(None).to_numpy(), size=len(extra), replace=True)
        C = pd.DataFrame({"domain": [x[0] for x in extra], "tranco_rank": [x[1] for x in extra],
                          "obs_time": pd.to_datetime(obs, utc=True), "label": 0, "source": "tranco", "n_urls": 0,
                          "pool": "C"})
        s = pd.concat([s, C])
    s = s.sort_values("obs_time", kind="stable").reset_index(drop=True)
    log.info("Tập làm giàu: %d tên miền (pool %s)", len(s), s.pool.value_counts().to_dict())
    s.to_parquet(path, index=False)
    return s


def step_enrich(cfg, args):
    from .enrich import enrich_dns, enrich_rdap
    s = select_enrich_sample(cfg)
    e, interim, raw = cfg["enrich"], cfg["paths"]["interim"], cfg["paths"]["raw"]
    doms = s["domain"].tolist()
    if args.what in ("dns", "both"):
        enrich_dns(doms, interim / "dns_cache.jsonl", workers=e["dns_workers"], timeout=e["dns_timeout"])
    if args.what in ("rdap", "both"):
        # phishing trước (quan trọng cho phần đo lường), benign sau
        doms = s.sort_values("label", ascending=False)["domain"].tolist()
        enrich_rdap(doms, interim / "rdap_cache.jsonl", raw / "iana_rdap_dns.json",
                    workers=e["rdap_workers"], min_interval=e["rdap_min_interval"], timeout=e["rdap_timeout"],
                    per_host=e.get("rdap_per_host", 3))


def step_measure(cfg, args):
    from .measure import run_measurement
    run_measurement(cfg)


def step_train(cfg, args):
    from .experiments import run_all
    run_all(cfg, quick=args.quick)


def step_benchmark(cfg, args):
    from .benchmark import run_benchmark
    if args.quick:
        run_benchmark(cfg, seeds=cfg["seeds"][:1], B=100)
    else:
        run_benchmark(cfg)


def main(argv=None):
    p = argparse.ArgumentParser(prog="nrdphish")
    p.add_argument("step", choices=["download", "prepare", "enrich", "measure", "train", "benchmark", "all"])
    p.add_argument("--config", default=None)
    p.add_argument("--force", action="store_true", help="tải lại dữ liệu")
    p.add_argument("--what", default="both", choices=["dns", "rdap", "both"])
    p.add_argument("--quick", action="store_true", help="chạy nhanh (ít seed, ít bootstrap)")
    args = p.parse_args(argv)
    cfg = load_config(args.config) if args.config else load_config()
    set_seed(cfg["seed"])
    steps = {"download": step_download, "prepare": step_prepare, "enrich": step_enrich,
             "measure": step_measure, "train": step_train, "benchmark": step_benchmark}
    if args.step == "all":
        for s in ("download", "prepare", "enrich", "measure", "train", "benchmark"):
            log.info("=== %s ===", s)
            steps[s](cfg, args)
    else:
        steps[args.step](cfg, args)


if __name__ == "__main__":
    sys.exit(main())
