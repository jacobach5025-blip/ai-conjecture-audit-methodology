#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
00_prepare_data.py — copy the verified 13-preprint inventory into data/ and record build metadata.

Sources (read-only):
  research/methodology-paper-13/corpus_13_inventory.csv
  research/methodology-paper-13/corpus_13_inventory.json
  research/methodology-paper-13/aggregate_stats.json

Outputs:
  data/corpus_13_inventory.csv
  data/corpus_13_inventory.json
  data/aggregate_stats.json
  data/build_meta.json

The script verifies byte-identical copies (SHA-256) and asserts the headline numbers against the
source JSON so that every downstream table and figure starts from the same verified record.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent.parent
SRC = ROOT / "research" / "methodology-paper-13"
DATA = PKG / "data"
DATA.mkdir(parents=True, exist_ok=True)

VERSION = "1.0.0"
RELEASE_DATE = "2026-12-28"
AUTHOR = "Gilboda, Ph.D."
ORCID = "0009-0007-7658-6561"
SNAPSHOT_KST = "2026-12-28 12:23 KST"  # snapshot of the source inventory (updated_kst)
FILES = ["corpus_13_inventory.csv", "corpus_13_inventory.json", "aggregate_stats.json"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    kst = ZoneInfo("Asia/Seoul")
    built = os.environ.get("BUILD_TS") or datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")
    meta = {
        "version": VERSION,
        "release_date": RELEASE_DATE,
        "author": AUTHOR,
        "orcid": ORCID,
        "built_kst": built,
        "source_snapshot_kst": SNAPSHOT_KST,
        "source_dir": "research/methodology-paper-13/",
        "data_files": {},
    }
    for name in FILES:
        src = SRC / name
        dst = DATA / name
        if not src.exists():
            raise FileNotFoundError(src)
        shutil.copyfile(src, dst)
        h_src, h_dst = sha256(src), sha256(dst)
        if h_src != h_dst:
            raise RuntimeError(f"copy mismatch: {name}")
        meta["data_files"][name] = {"sha256": h_dst, "bytes": dst.stat().st_size}
        print(f"copied {name}: {dst.stat().st_size} bytes sha256={h_dst[:16]}...")

    agg = json.loads((DATA / "aggregate_stats.json").read_text(encoding="utf-8"))
    inv = json.loads((DATA / "corpus_13_inventory.json").read_text(encoding="utf-8"))

    # ---- headline sanity assertions (must equal the source aggregate_stats.json) ----
    expected = {
        "corpus_count": 13,
        "conjecture_count": 11,
        "papers_with_af3": 12,
        "papers_without_af3": 1,
        "af3_jobs_sum": 43,
        "af3_models_sum": 215,
        "af3_jobs_unique": 42,
        "af3_models_unique": 210,
        "deleted_uniprot_total": 9,
        "self_falsification_items_total": 23,
        "verified_numbers_json_papers_count": 12,
    }
    for k, v in expected.items():
        if agg[k] != v:
            raise AssertionError(f"{k}: expected {v}, got {agg[k]}")
    assert agg["template_free_full_papers"] == ["279", "270"]
    assert set(agg["template_free_partial_papers"]) == {"129", "282"}
    assert len(agg["template_on_only_papers"]) == 8
    assert len(agg["shuffle_control_papers"]) == 8
    assert agg["deleted_uniprot_papers"] == ["170", "269", "270", "145"]
    assert set(agg["has_clash_sub2A_explicit_papers"]) == {"281", "25", "269", "270", "145", "129", "282"}
    assert agg["has_clash_sub2A_borderline_papers"] == ["170"]
    assert len(agg["self_falsification_papers"]) == 11
    assert set(agg["claim_withdrawal_papers"]) == {"292-P1", "292-P3", "281", "25", "170", "145"}
    assert len(agg["prior_audit_zero_papers"]) == 8
    assert set(agg["prior_audit_six_team_papers"]) == {"281", "25"}
    assert len(inv["papers"]) == 13
    assert all(all(p["cff_check"].values()) for p in inv["papers"]), "CFF cross-check failed"
    assert sum(len(p["self_falsification"]) for p in inv["papers"]) == 23

    (DATA / "build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote data/build_meta.json  built_kst =", built)


if __name__ == "__main__":
    main()
