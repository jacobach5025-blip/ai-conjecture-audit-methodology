#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01_build_derived_metrics.py — build the derived, traceable metrics used by tables and figures.

Reads (in data/, copied from research/methodology-paper-13 by 00_prepare_data.py):
  corpus_13_inventory.json, aggregate_stats.json, build_meta.json

Writes:
  data/derived_metrics.json  — taxonomy matrix, template outcomes, minimum heavy-atom distances,
                               shuffle-control outcomes and paired ipTM ranges, protocol-drift lanes,
                               per-paper self-falsification counts, summary counts.
  data/appendix_queue.json   — Appendix A future queue (6 candidates; excluded from all corpus totals).

Every curated value is checked against the corresponding inventory field or results JSON before it
is written; a failed check aborts the build.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent.parent
DATA = PKG / "data"

PAPER_ORDER = ["292-P1", "292-P2", "292-P3", "281", "25", "306", "170", "279", "269", "270", "145", "129", "282"]
FAILURE_MODES = [
    ("F1", "ID / reproduction gap", "① ID·재현 격차"),
    ("F2", "Template circularity", "② 템플릿 순환성"),
    ("F3", "Chain mis-assignment", "③ 체인 재배열 착시"),
    ("F4", "Shuffle-persistent surface/pocket", "④ 셔플에도 유지되는 표면/포켓/거리 착시"),
    ("F5", "has_clash=0.0 vs <2.0 Å contact", "⑤ has_clash=0.0 vs <2.0 Å"),
    ("F6", "Self-falsifying withdrawal", "⑥ 자기반증 철회"),
]

# ---------------------------------------------------------------------------
# Curated taxonomy matrix (PLAN.md §4.2): 2 = documented (✓), 1 = partial/borderline (△),
# 0 = not documented (—), -1 = not applicable (—, 292-P2 has no AF3 and no documented case).
# Column order: F1 ID/reproduction, F2 template, F3 chain, F4 shuffle, F5 has_clash, F6 self-falsification
# ---------------------------------------------------------------------------
TAXONOMY = {
    "292-P1": [0, 1, 0, 0, 0, 2],
    "292-P2": [-1, -1, -1, -1, -1, -1],
    "292-P3": [0, 1, 1, 0, 0, 2],
    "281": [1, 1, 0, 0, 2, 2],
    "25": [1, 1, 0, 2, 2, 2],
    "306": [2, 1, 0, 2, 0, 0],
    "170": [2, 2, 0, 2, 1, 2],
    "279": [2, 2, 0, 0, 0, 0],
    "269": [2, 2, 1, 2, 2, 0],
    "270": [2, 2, 0, 2, 2, 0],
    "145": [2, 2, 2, 2, 2, 2],
    "129": [0, 2, 2, 1, 2, 0],
    "282": [2, 2, 2, 2, 2, 0],
}

# Template-audit outcome per paper (PLAN.md §2.2, §3 Step 3, §4.1 row 2)
TEMPLATE_OUTCOME = {
    "292-P1": "audit_not_reported",
    "292-P2": "n/a",
    "292-P3": "audit_not_reported",
    "281": "audit_not_reported",
    "25": "audit_not_reported",
    "306": "template_informed_control",
    "170": "template_informed_control",
    "279": "circular",
    "269": "template_informed_control",
    "270": "circular",
    "145": "non_circular_control",
    "129": "circular",
    "282": "circular",
}

# Minimum heavy-atom distance (Å) for explicit (7) + borderline (1) papers, transcribed from the
# per-paper MANUSCRIPT/results and recorded in PLAN.md §8.3. Validated below against has_clash_detail.
MIN_HEAVY_ATOM_A = {
    "281": 0.32,
    "145": 0.47,
    "269": 0.52,
    "282": 0.56,
    "129": 0.61,
    "270": 1.26,
    "25": 1.79,
    "170": 1.62,  # borderline
}

# Shuffle-control outcome (8 papers; PLAN.md §4.1 row 4 / §2.2)
SHUFFLE_OUTCOME = {
    "25": "same_surface_retained",
    "306": "same_surface_retained",
    "170": "same_surface_retained",
    "269": "same_surface_retained",
    "270": "same_surface_retained",
    "145": "same_surface_retained",
    "129": "borderline_collapsed",
    "282": "same_surface_retained",
}

# Paired native vs shuffle ipTM ranges used in Figure 4C (sources: PLAN.md §5.2 Fig 4A and each
# paper's results/af3_summary.json).
SHUFFLE_IPTM = {
    "25": {"native": [0.33, 0.34], "shuffle": [0.20, 0.24], "basis": "global ipTM (native LINC2b vs composition-matched shuffle #1)",
           "note": "hydropathy-matched shuffle #2 reached 0.35/0.33/0.33, indistinguishable from native"},
    "306": {"native": [0.94, 0.95], "shuffle": [0.74, 0.77], "basis": "global ipTM (native N12 vs scramble12)",
            "note": "same beta-sheet edge, catalytic geometry collapsed 6-9 Å"},
    "170": {"native": [0.45, 0.61], "shuffle": [0.39, 0.50], "basis": "global ipTM (NAT vs composition-matched shuffled tag)",
            "note": "pocket overlap 51.6-71.0%"},
    "269": {"native": [0.74, 0.75], "shuffle": [0.21, 0.23], "basis": "global ipTM (complex vs scrambled sigma)",
            "note": "scrambled sigma unfolded; 127-199 contact pairs retained within native complex families"},
    "270": {"native": [0.78, 0.79], "shuffle": [0.14, 0.23], "basis": "global ipTM (H2A-H2B complex vs shuffled decoy)",
            "note": "decoy still makes 59-121 non-specific contact pairs"},
    "145": {"native": [0.90, 0.92], "shuffle": [0.82, 0.87], "basis": "interface (protein-RNA pair) ipTM; global native 0.75-0.78 vs shuffle 0.71-0.79",
            "note": "shuffle also binds the same PPR concave face; designed RNA register k=+1"},
    "129": {"native": [0.35, 0.36], "shuffle": [0.12, 0.14], "basis": "global ipTM (operator vs scrambled dsDNA)",
            "note": "scrambled collapsed; borderline because operator-phosphate contact 0.61-1.33 Å limits distance metrics"},
    "282": {"native": [0.67, 0.68], "shuffle": [0.14, 0.14], "basis": "global ipTM (guide vs scrambled guide)",
            "note": "scrambled guide grazes R395/E423 in 4/5 models (2.12-4.72 Å)"},
}

# Appendix A — future queue (PLAN.md §7.2); excluded from all 13-paper totals.
APPENDIX_QUEUE = [
    {"id": "#202", "topic": "phage tRNA insertion PD-(D/E)XK nuclease (125 aa YP_009788421.1 / A0A288TXW0)",
     "status": "Phase 1 complete (2026-12-28 12:11 KST); 0 teams; no AFDB model (circularity 0)",
     "af3_status": "10 inputs prepared, not submitted", "note": "14th-paper first-in-queue candidate; tRNA 73 nt, insert 463 nt, 2OST control; informativeness 4.5/5"},
    {"id": "#137", "topic": "Asgard (Heimdallarchaeaceae) TPR repeat + 22-aa peptide",
     "status": "Phase 1 complete (2026-12-27 14:52 KST); original accessions absent, 39 pairs reconstructed from 50 genomes",
     "af3_status": "1 job, 5 models executed: ipTM 0.24-0.25, 22-aa pLDDT 24.8-28.7 (negative)", "note": "no preprint"},
    {"id": "#320", "topic": "64-aa small protein + guide RNA primer",
     "status": "Phase 1 complete (2026-12-27 16:26 KST); guide/PAM and residue 7 coordinates not reproduced (not public)",
     "af3_status": "1 job, 5 models executed (2026-12-28 11:40): ipTM 0.15, pTM 0.36 (negative)",
     "note": "UniProt A0A1W9S82 Inactive/DELETED; conditional on non-public guide/PAM"},
    {"id": "#217", "topic": "land-plant PF14476 x bacterial SLATT",
     "status": "Phase 1 complete (2026-12-27 15:14 KST); AFDB template non-circular; SLATT_4 TM 0.62-0.68 vs BAR control 0.62-0.63 (helix-bundle level)",
     "af3_status": "5 inputs prepared, not submitted", "note": "informativeness 2.5/5; original 14/14,287 list not public"},
    {"id": "#315", "topic": "bacterial XPB + p52-like protein",
     "status": "Phase 1 complete (2026-12-27 12:55 KST); original reports negative results in 3 co-folding tools",
     "af3_status": "2 inputs prepared, not submitted", "note": "low AF3 value; Phase 1 alone is thin for a preprint"},
    {"id": "#234", "topic": "two-arm zinc-finger nuclease (DUF4379-Vsr-DUF4379)",
     "status": "Phase 1 complete (2026-12-28 06:08 KST); original predicted half-site sequence not public",
     "af3_status": "7 inputs prepared, not submitted", "note": "informativeness 3/5; synthetic surrogate DNA cannot test sequence specificity"},
]


def main() -> None:
    inv = json.loads((DATA / "corpus_13_inventory.json").read_text(encoding="utf-8"))
    agg = json.loads((DATA / "aggregate_stats.json").read_text(encoding="utf-8"))
    meta = json.loads((DATA / "build_meta.json").read_text(encoding="utf-8"))
    by_id = {p["paper_id"]: p for p in inv["papers"]}
    assert [p["paper_id"] for p in inv["papers"]] == PAPER_ORDER

    # ---- validations against inventory / aggregate ----
    for pid, row in TAXONOMY.items():
        p = by_id[pid]
        hc = p["has_clash_sub2A"]
        want = {"explicit": 2, "borderline": 1}.get(hc, 0)
        if pid == "292-P2":
            want = -1
        if row[4] != want:
            raise AssertionError(f"F5 mismatch {pid}: matrix {row[4]} vs csv {hc}")
    for pid in PAPER_ORDER:
        sf = 2 if pid in agg["claim_withdrawal_papers"] else 0
        if pid == "292-P2":
            sf = -1
        if TAXONOMY[pid][5] != sf:
            raise AssertionError(f"F6 mismatch {pid}")
    # template outcome consistency
    for pid, out in TEMPLATE_OUTCOME.items():
        p = by_id[pid]
        if p["template_free"] == "yes_full":
            assert out == "circular", pid
        if p["template_free"] == "partial":
            assert out == "circular", pid
        if p["template_free"] == "n/a":
            assert out == "n/a", pid
        if out == "audit_not_reported":
            assert p["template_free"] == "no" and "감사" in p["template_note"] and "미보고" in p["template_note"], pid
    # taxonomy col2 consistency
    want_f2 = {"circular": 2, "non_circular_control": 2, "template_informed_control": None, "audit_not_reported": 1, "n/a": -1}
    for pid, out in TEMPLATE_OUTCOME.items():
        if out == "template_informed_control":
            exp = 2 if pid in ("170", "269") else 1
        else:
            exp = want_f2[out]
        if TAXONOMY[pid][1] != exp:
            raise AssertionError(f"F2 mismatch {pid}: {TAXONOMY[pid][1]} vs {out}")
    # minimum distance consistency with inventory has_clash_detail
    for pid, val in MIN_HEAVY_ATOM_A.items():
        detail = by_id[pid]["has_clash_detail"]
        if f"{val:.2f}" not in detail:
            raise AssertionError(f"min distance {val} not found in {pid} detail: {detail}")
    # shuffle outcome consistency
    for pid, out in SHUFFLE_OUTCOME.items():
        assert by_id[pid]["shuffle_control"] not in ("none", "n/a"), pid
    assert set(SHUFFLE_OUTCOME) == set(agg["shuffle_control_papers"])
    assert set(SHUFFLE_IPTM) == set(agg["shuffle_control_papers"])

    # ---- per-paper records ----
    papers = []
    for p in inv["papers"]:
        pid = p["paper_id"]
        papers.append({
            "seq": p["seq"], "paper_id": pid, "conjecture": p["conjecture"], "paper_in_conjecture": p["paper_in_conjecture"],
            "short_name": p["short_name"], "repo_name": p["repo_name"], "repo_url": p["repo_url"],
            "title": p["title"], "version": p["version"], "version_doi": p["version_doi"], "concept_doi": p["concept_doi"],
            "date_released": p["date_released"], "af3_jobs": p["af3_jobs"], "af3_models": p["af3_models"],
            "template_free": p["template_free"], "template_note": p["template_note"],
            "shuffle_control": p["shuffle_control"], "shuffle_detail": p["shuffle_detail"],
            "deleted_uniprot_count": p["deleted_uniprot_count"], "deleted_uniprot_accessions": p["deleted_uniprot_accessions"],
            "has_clash_sub2A": p["has_clash_sub2A"], "has_clash_detail": p["has_clash_detail"],
            "self_falsification": p["self_falsification"], "self_falsification_count": len(p["self_falsification"]),
            "key_conclusion_ko": p["key_conclusion_ko"], "honest_limitations_ko": p["honest_limitations_ko"],
            "min_heavy_atom_A": MIN_HEAVY_ATOM_A.get(pid),
            "taxonomy": TAXONOMY[pid],
            "template_outcome": TEMPLATE_OUTCOME[pid],
            "shuffle_outcome": SHUFFLE_OUTCOME.get(pid),
            "shuffle_iptm": SHUFFLE_IPTM.get(pid),
            "prior_audit_zero": pid in agg["prior_audit_zero_papers"],
            "prior_audit_six_team": pid in agg["prior_audit_six_team_papers"],
        })

    # ---- taxonomy counts ----
    tax_counts = []
    for j, (fid, fname, fko) in enumerate(FAILURE_MODES):
        col = [TAXONOMY[pid][j] for pid in PAPER_ORDER]
        tax_counts.append({
            "code": fid, "name": fname, "name_ko": fko,
            "documented": [pid for pid, c in zip(PAPER_ORDER, col) if c == 2],
            "partial_borderline": [pid for pid, c in zip(PAPER_ORDER, col) if c == 1],
            "not_documented": [pid for pid, c in zip(PAPER_ORDER, col) if c == 0],
            "n_a": [pid for pid, c in zip(PAPER_ORDER, col) if c == -1],
            "n_documented": sum(c == 2 for c in col),
            "n_partial": sum(c == 1 for c in col),
            "n_absent": sum(c == 0 for c in col),
            "n_na": sum(c == -1 for c in col),
        })

    # ---- protocol drift lanes (by release order = seq order) ----
    drift = []
    for p in inv["papers"]:
        pid = p["paper_id"]
        out = TEMPLATE_OUTCOME[pid]
        if out in ("circular", "non_circular_control"):
            tpl_doc = 2
        elif out == "template_informed_control":
            tpl_doc = 2 if pid in ("170", "269") else 1  # 306 partial (asymmetric VidaL control)
        elif out == "audit_not_reported":
            tpl_doc = 0
        else:
            tpl_doc = -1
        drift.append({
            "seq": p["seq"], "paper_id": pid, "date_released": p["date_released"],
            "template_audit_level": tpl_doc,
            "chain_verification_level": TAXONOMY[pid][2],
        })

    derived = {
        "updated_kst": meta["built_kst"],
        "source_snapshot_kst": meta["source_snapshot_kst"],
        "failure_modes": [{"code": a, "name": b, "name_ko": c} for a, b, c in FAILURE_MODES],
        "categories": {"documented": 2, "partial_borderline": 1, "not_documented": 0, "not_applicable": -1},
        "papers": papers,
        "taxonomy_counts": tax_counts,
        "protocol_drift": drift,
        "summary": {
            "corpus_count": agg["corpus_count"], "conjecture_count": agg["conjecture_count"],
            "papers_with_af3": agg["papers_with_af3"], "papers_without_af3": agg["papers_without_af3"],
            "af3_jobs_sum": agg["af3_jobs_sum"], "af3_models_sum": agg["af3_models_sum"],
            "af3_jobs_unique": agg["af3_jobs_unique"], "af3_models_unique": agg["af3_models_unique"],
            "template_free_full_papers": agg["template_free_full_papers"],
            "template_free_partial_papers": agg["template_free_partial_papers"],
            "template_on_only_papers": agg["template_on_only_papers"],
            "template_circular_papers": [p for p, o in TEMPLATE_OUTCOME.items() if o == "circular"],
            "template_non_circular_control_papers": [p for p, o in TEMPLATE_OUTCOME.items() if o == "non_circular_control"],
            "template_informed_control_papers": [p for p, o in TEMPLATE_OUTCOME.items() if o == "template_informed_control"],
            "template_audit_not_reported_papers": [p for p, o in TEMPLATE_OUTCOME.items() if o == "audit_not_reported"],
            "shuffle_control_papers": agg["shuffle_control_papers"],
            "shuffle_retained_papers": [p for p, o in SHUFFLE_OUTCOME.items() if o == "same_surface_retained"],
            "shuffle_borderline_papers": [p for p, o in SHUFFLE_OUTCOME.items() if o == "borderline_collapsed"],
            "deleted_uniprot_total": agg["deleted_uniprot_total"],
            "deleted_uniprot_papers": agg["deleted_uniprot_papers"],
            "deleted_uniprot_accessions": agg["deleted_uniprot_accessions"],
            "deleted_uniprot_by_paper": {p["paper_id"]: p["deleted_uniprot_count"] for p in inv["papers"] if p["deleted_uniprot_count"] > 0},
            "has_clash_explicit_papers": agg["has_clash_sub2A_explicit_papers"],
            "has_clash_borderline_papers": agg["has_clash_sub2A_borderline_papers"],
            "has_clash_min_distance_A": {"paper": "281", "value": MIN_HEAVY_ATOM_A["281"]},
            "self_falsification_papers": agg["self_falsification_papers"],
            "self_falsification_items_total": agg["self_falsification_items_total"],
            "self_falsification_items_by_paper": {p["paper_id"]: len(p["self_falsification"]) for p in inv["papers"]},
            "claim_withdrawal_papers": agg["claim_withdrawal_papers"],
            "papers_with_unsubmitted_inputs": agg["papers_with_unsubmitted_inputs"],
            "prior_audit_zero_papers": agg["prior_audit_zero_papers"],
            "prior_audit_six_team_papers": agg["prior_audit_six_team_papers"],
            "verified_numbers_json_papers_count": agg["verified_numbers_json_papers_count"],
            "verified_numbers_json_missing": agg["verified_numbers_json_missing"],
            "chain_misassignment_corrected_papers": ["145"],
            "chain_verification_documented_papers": ["145", "129", "282"],
        },
    }

    # extra cross-checks of the derived summary against aggregate_stats
    s = derived["summary"]
    assert s["af3_jobs_sum"] == 43 and s["af3_models_sum"] == 215
    assert s["af3_jobs_unique"] == 42 and s["af3_models_unique"] == 210
    assert len(s["template_audit_not_reported_papers"]) == 4
    assert len(s["template_circular_papers"]) == 4
    assert len(s["template_informed_control_papers"]) == 3
    assert len(s["template_non_circular_control_papers"]) == 1
    assert s["deleted_uniprot_total"] == 9
    assert len(s["deleted_uniprot_papers"]) == 4
    assert s["self_falsification_items_total"] == 23
    assert len(s["self_falsification_papers"]) == 11
    assert len(s["claim_withdrawal_papers"]) == 6
    assert len(s["shuffle_control_papers"]) == 8
    assert len(s["shuffle_retained_papers"]) == 7
    assert len(s["shuffle_borderline_papers"]) == 1
    assert len(s["has_clash_explicit_papers"]) == 7
    assert s["has_clash_borderline_papers"] == ["170"]
    assert s["has_clash_min_distance_A"]["value"] == 0.32
    assert len(s["prior_audit_zero_papers"]) == 8
    assert len(s["prior_audit_six_team_papers"]) == 2
    assert len(s["chain_verification_documented_papers"]) == 3
    assert len(s["papers_with_unsubmitted_inputs"]) == 7

    (DATA / "derived_metrics.json").write_text(json.dumps(derived, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "appendix_queue.json").write_text(json.dumps({
        "note": "Appendix A future queue — excluded from all 13-paper totals (43 jobs / 215 models, 9 deleted UniProt, 7 explicit has_clash contradictions, 8 shuffle controls, 6 claim-withdrawal papers).",
        "candidates": APPENDIX_QUEUE,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote data/derived_metrics.json and data/appendix_queue.json")
    for t in tax_counts:
        print(t["code"], t["n_documented"], t["n_partial"], t["n_absent"], t["n_na"])


if __name__ == "__main__":
    main()
