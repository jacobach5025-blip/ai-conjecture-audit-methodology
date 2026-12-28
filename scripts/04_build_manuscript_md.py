#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
04_build_manuscript_md.py — assemble MANUSCRIPT.md (English preprint) from prose + generated tables.

Tables (tables/*.md) and numbers are read from data/derived_metrics.json and data/aggregate_stats.json;
no numeric table cell is typed in the prose. The update stamp is read from data/build_meta.json.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
DATA = PKG / "data"
TAB = PKG / "tables"


def read_table(name: str) -> str:
    return (TAB / name).read_text(encoding="utf-8").strip()


def main() -> None:
    dm = json.loads((DATA / "derived_metrics.json").read_text(encoding="utf-8"))
    inv = json.loads((DATA / "corpus_13_inventory.json").read_text(encoding="utf-8"))
    agg = json.loads((DATA / "aggregate_stats.json").read_text(encoding="utf-8"))
    meta = json.loads((DATA / "build_meta.json").read_text(encoding="utf-8"))
    S = dm["summary"]
    BUILT = meta["built_kst"]
    SNAP = meta["source_snapshot_kst"]
    by_id = {p["paper_id"]: p for p in inv["papers"]}

    t0 = read_table("table0_headline.md")
    t1 = read_table("table1_corpus.md")
    t2 = read_table("table2_sop.md")
    t3 = read_table("table3_failure_modes.md")
    t4 = read_table("table4_self_falsification.md")

    # References [1]-[13] generated from the inventory (exact Version + Concept DOIs)
    refs_corpus = []
    for p in inv["papers"]:
        refs_corpus.append(
            f"[{p['seq']}] Gilboda, Ph.D. (2026). *{p['title']}*. Version {p['version']}, released {p['date_released']}. "
            f"Zenodo preprint. Version DOI: {p['version_doi']}; Concept DOI: {p['concept_doi']}. "
            f"Repository: {p['repo_url']} (paper `{p['paper_id']}`; Conjecture #{p['conjecture']})."
        )
    refs_block = "\n\n".join(refs_corpus)

    appendix_rows = json.loads((DATA / "appendix_queue.json").read_text(encoding="utf-8"))["candidates"]
    app_lines = ["| Candidate | Topic | Status (snapshot " + SNAP + ") | AF3 status | Note |", "|---|---|---|---|---|"]
    for c in appendix_rows:
        app_lines.append(f"| **{c['id']}** | {c['topic']} | {c['status']} | {c['af3_status']} | {c['note']} |")
    appendix_table = "\n".join(app_lines)

    md = f"""# Independent Computational Auditing of AI-Generated Biological Conjectures: A 13-Preprint Protocol, Failure-Mode Taxonomy, and Corpus

**Author:** Gilboda, Ph.D. · ORCID [0009-0007-7658-6561](https://orcid.org/0009-0007-7658-6561) · `@gilboda1`
**Version:** 1.0.0 · **Release date:** 2026-12-28 · **Resource type:** Preprint (computational; not peer reviewed; no wet-lab data)
**Corpus snapshot:** {SNAP} · **Build:** {BUILT}
**Data record:** `data/corpus_13_inventory.csv`, `data/corpus_13_inventory.json`, `data/aggregate_stats.json`
**Companion Korean typeset version:** `MANUSCRIPT_KO.pdf`

> **업데이트: {BUILT}**

---

## Abstract

**Background.** Public conjecture platforms now host hundreds of AI-generated biological hypotheses, many released as short preprints whose main quantitative support is a structure prediction, frequently from AlphaFold 3 (AF3). Independent audits of such hypotheses remain ad hoc, and the same tools that generated a conjecture are often used to evaluate it.

**Objective.** To formalize, from a complete re-verification of 13 Zenodo preprints covering 11 Claude Conjectures released 26–28 December 2026, a reusable audit protocol, a failure-mode taxonomy, and a quantitative corpus record.

**Methods and results.** Twelve preprints used AF3 and reported {S['af3_jobs_sum']} jobs and {S['af3_models_sum']} models ({S['af3_jobs_unique']} unique jobs and {S['af3_models_unique']} unique models after excluding one reused wild-type job); 13/13 carry a latest Version DOI and a Concept DOI and were listed as Publication/Preprint at the snapshot. We define a six-step audit protocol with explicit stop/re-run gates: (1) scoped prior-audit ledger; (2) primary-record reproduction and identifier survival; (3) template circularity audit; (4) chain identity from output mmCIF; (5) composition- or hydropathy-matched shuffle and template-free self-falsification; (6) disclosure and version control. Six failure modes are quantified across the corpus: identifier loss and reproduction gaps ({S['deleted_uniprot_total']} deleted UniProt records in {len(S['deleted_uniprot_papers'])} preprints); template circularity ({len(S['template_circular_papers'])} circular, {len(S['template_non_circular_control_papers'])} non-circular control, {len(S['template_informed_control_papers'])} template-informed controls, {len(S['template_audit_not_reported_papers'])} without an audit record); chain mis-assignment ({len(S['chain_misassignment_corrected_papers'])} corrected; explicit output-mmCIF verification documented in {len(S['chain_verification_documented_papers'])}); shuffle-persistent surface, pocket or contact geometry ({len(S['shuffle_retained_papers'])} of 8 shuffle controls, 1 borderline); contradiction between `has_clash = 0.0` and heavy-atom contacts below 2.0 Å ({len(S['has_clash_explicit_papers'])} explicit, 1 borderline; minimum 0.32 Å); and self-falsification leading to withdrawal or downgrade ({len(S['claim_withdrawal_papers'])} preprints; {S['self_falsification_items_total']} ledger items across {len(S['self_falsification_papers'])} preprints). Protocol drift is documented in the earliest four preprints.

**Conclusion.** A reproducible audit is one in which every reported number traces to a public record, a versioned output file, and a stated decision rule. This paper is a methodological record; it is not a priority claim and not experimental validation, and all 13 audited preprints remain computational and un-peer-reviewed.

**Keywords:** AI-generated conjectures · research audit · AlphaFold 3 · template circularity · chain identity · negative controls · self-falsification · preprint reproducibility · failure-mode taxonomy

---

## 1. Introduction

AI-assisted hypothesis generation has moved from private drafts into public, timestamped registers. On the Claude Conjectures platform, a snapshot taken on 2026-12-28 05:44 KST listed a catalogue of 270 entries, 237 with status Open, and a pool of 76 entries for which no independent audit team had been recorded [15]. These entries are not informal notes: a typical conjecture names a protein family, a genomic locus or a structural fold, and is accompanied by sequence analyses, conservation counts, or predicted complexes. Within three days (26–28 December 2026), the same one-person analysis pipeline produced and archived 13 Zenodo preprints that examined 11 of these conjectures [1]–[13]. The volume is the point: if conjectures are now produced faster than they can be checked, the checking step itself must become explicit, repeatable, and reportable.

Independent computational auditing faces three systematic hazards. The first is **circularity of evidence**: an AlphaFold Database (AFDB) model or an AF3 job can retrieve a template that is a homologue of the very fold being claimed, so a high confidence score may merely confirm that a known family resembles itself. The second is **identifier and record decay**: UniProt accessions cited by a conjecture may be Inactive or DELETED, genomic coordinates may not match a reference assembly, and summary statistics may rest on listings that are not public. The third is **over-interpretation of confidence and contact metrics**: AF3 reports `has_clash = 0.0` while local heavy-atom distances can fall far below 2.0 Å; a positive control or a shuffled sequence can occupy the same pocket as the designed binder; and five models from one seed are not five independent experiments. A further, subtler hazard is **evaluator alignment**: the same structural-prediction machinery that inspired a conjecture is often the only instrument used to test it.

Existing reports on individual conjectures are typically self-contained and idiosyncratic. What is lacking is not another case report but a **shared protocol and a common ledger** that make audits comparable across conjectures, distinguish a genuine mismatch from an unverified claim, and require an auditor to record what they themselves withdrew. We do not claim precedence in the broad area of model criticism or reproducibility studies; rather, we ask what procedural steps actually emerged when 13 audits were re-examined together, and which failures recur.

This paper reports that synthesis. Its contributions are: (i) a **six-step audit protocol** (SOP) with explicit inputs, outputs, and gates, reconstructed post hoc from the 13 audits; (ii) a **six-mode failure taxonomy** with empirical counts, including the distinction between explicit and borderline contradictions; (iii) a **quantitative corpus record** of 13 preprints, 11 conjectures, 43 AF3 jobs and 215 models (42 unique jobs and 210 unique models); (iv) a **self-falsification ledger** of 23 curated items across 11 preprints, of which 6 preprints explicitly withdrew or downgraded a hypothesis; and (v) a **reproducible data and build package** containing the inventory, tables, five figures, generation scripts, and checksums.

The scope is deliberately narrow. We analyze only the 13 preprints with Concept DOIs released 26–28 December 2026 from one analysis pipeline; six additional in-progress candidates are listed in Appendix A and excluded from every corpus total. We do not assert that any audited hypothesis is true or false in a biological sense, we do not present AF3 confidence as binding affinity or catalytic evidence, and we make no priority claim: "0 prior audits" statements in the corpus are scoped to the public indexes searched on the stated dates and exclude X (Twitter). All audited preprints are computational and have not been peer reviewed.

## 2. Methods

### 2.1 Corpus definition, inclusion and exclusion

The corpus unit is **one Concept DOI = one preprint**. All 13 preprints in the source inventory [1]–[13] were included if they: (a) had a Zenodo Concept DOI and a latest Version DOI by the snapshot ({SNAP}); (b) were released between 26 and 28 December 2026; and (c) were produced by the same one-person analysis pipeline, so that their reporting conventions could be compared like with like. Conjecture #292 was split into three preprints (292-P1, 292-P2, 292-P3) and therefore contributes three corpus rows but one Conjecture ID; the remaining 10 preprints each cover one distinct Conjecture, giving **{S['corpus_count']} preprints and {S['conjecture_count']} Conjectures**. One preprint (292-P2) is a public GWAS summary-statistic re-analysis with no AF3 content ({S['papers_without_af3']} of {S['corpus_count']} corpus preprints); the other {S['papers_with_af3']} used AF3.

Six additional candidates (#202, #137, #320, #217, #315, #234) are in progress: they have Phase 1 results and, for two of them, partial AF3 runs, but no preprint DOI. They are excluded from all totals and listed only in Appendix A as a future queue for a hypothetical v1.1. At the snapshot, 13/13 corpus preprints were listed on Zenodo with resource type **Publication / Preprint**; each had a latest Version DOI and a Concept DOI; all 13 `CITATION.cff` records passed a three-way check of version, release date, and DOI against the inventory.

### 2.2 The six-step audit protocol (SOP)

The SOP was reconstructed from the procedures actually recorded in the 13 packages and is summarized in **Table 2**. Each step is defined by its purpose, inputs, core operation, outputs, and a **gate** that determines whether work may proceed, must stop, or must be re-run. In brief:

1. **Scoped prior-audit ledger.** Search GitHub repositories and issues, Zenodo (falling back to DataCite if blocked), Europe PMC, Crossref, OpenAlex, PostPrint and general web indexes; record the KST timestamp, queries and hits; if zero prior audits were found, write "searched public indexes on YYYY-MM-DD only; not a priority claim" and state that X was not searched. Gate: if a prior audit exists, no novelty claim is made and only the difference is claimed.
2. **Primary-record reproduction and identifier survival.** Recompute original numbers from GenBank/RefSeq, UniProtKB, UniParc, AlphaFold DB, PDB, Ensembl/1000G/gnomAD; check UniProt `Inactive/DELETED` status and recover sequences through UniParc or GenBank/RefSeq; record original-text corrections. Gate: an unrecoverable sequence makes AF3 conditional on a stated surrogate, and non-public statistics are marked `[unverified]` rather than treated as errors.
3. **Template circularity audit.** Read AFDB template records and AF3 `useStructureTemplate` flags and template hits; judge whether templates are homologues of the claimed fold; require a template-free re-run for any circular verdict; label asymmetric positive-control template hits as **template-informed**.
4. **Chain identity from output mmCIF.** For every model, assert chain labels (`label_asym_id`), sequences, residue/atom/token counts against the expected chains; record residue-number offsets and pLDDT conventions; if a mis-assignment is found, halt the analysis and delete any claim based on it.
5. **Composition- or hydropathy-matched shuffle and template-free self-falsification.** Pre-define metrics (ipTM/pTM, chain-pair ipTM, pLDDT, cross-chain PAE minimum, minimum heavy-atom distance, pocket overlap); run shuffled or scrambled controls, template-free replicates and where relevant hydropathy-matched shuffles; scan for heavy-atom contacts below 2.0 Å against `has_clash = 0.0`. Gate: withdraw a specificity claim if the shuffle closes the confidence gap, occupies the same pocket or surface, or fails to reproduce catalytic geometry.
6. **Disclosure and version control.** Maintain a NOT-claimed list and an `[unverified]` ledger; use semantic versions with Version DOI and Concept DOI, changelogs, ORCID, licences, a common package layout, and a QA gate. Gate: a QA failure blocks release or DOI minting; corrections are issued only as a new version.

**Table 2. Six-step audit protocol: inputs, outputs and gates (generated)**

{t2}

### 2.3 Quantification rules for the corpus

All corpus counts are computed from `data/corpus_13_inventory.json` and `data/aggregate_stats.json` by the scripts in `scripts/`, and cross-checked against each preprint's `CITATION.cff` and `MANUSCRIPT.md`.

- **AF3 jobs and models.** A job is a completed AlphaFold Server job; prepared but unsubmitted input JSONs are excluded from totals and listed separately (`papers_with_unsubmitted_inputs`, {len(S['papers_with_unsubmitted_inputs'])} preprints). Models are the reported executed models (5 per job). The corpus sum is {S['af3_jobs_sum']} jobs / {S['af3_models_sum']} models. The **unique** count is {S['af3_jobs_unique']} jobs / {S['af3_models_unique']} models because the 292-P3 wild-type job reuses the five models of 292-P1 job J1.
- **Template-free status.** `yes_full` if every AF3 job set `useStructureTemplate: false`; `partial` if some jobs did (one of three in both #129 and #282); `no` if all jobs were template-ON; `n/a` if no AF3 was run.
- **Template-audit outcome.** `circular` (AFDB templates are homologues of the claimed fold), `non_circular_control` (AFDB templates are unrelated folds), `template_informed_control` (only the positive control matched a template; asymmetric), or `audit_not_reported` (template ON with no template-hit record).
- **Shuffle controls.** Composition-matched amino-acid or nucleotide shuffles, the hydropathy-matched block shuffle of #25, or the reversed-spacer guide of #282. The specific design is listed in Table 1.
- **Deleted UniProt records.** Accessions explicitly described in a preprint as UniProtKB `Inactive/DELETED`; UniParc-only identifiers and gene deletions are not counted.
- **`has_clash` contradiction.** `explicit` when the preprint text records both `has_clash = 0.0` and heavy-atom distances below 2.0 Å; `borderline` when the sub-2.0 Å minimum appears in a table without being named as a clash anomaly.
- **Self-falsification ledger.** An item is a claim or interpretation withdrawn, downgraded or refuted by the preprint itself (in its changelog or conclusions), including negative-result disclosures and corrections. A subset of preprints explicitly withdraws or downgrades a hypothesis (`claim_withdrawal_papers`, {len(S['claim_withdrawal_papers'])}). Corrections of another document (the source conjecture) are recorded separately as corrections, not as self-falsification.

### 2.4 Structural metrics and circularity definitions

Where a preprint reported AF3 metrics, we use its own recomputed values: ipTM and pTM; chain-pair ipTM; Cα or all-atom pLDDT (stated per comparison); chain-pair PAE minima; minimum heavy-atom distance between chains; counts of atom pairs below 2.0, 1.5 and 1.0 Å; pocket overlap (Jaccard index or percentage of the reference pocket); and catalytic-residue-to-substrate distances. A fold-similarity claim is treated as **template-circular** when an AFDB template used to build the AlphaFold DB model belongs to the same protein family or fold as the claim, unless a template-free AF3 or equivalent control supports it. A template-ON AF3 job whose positive control matches a homologue template while the test peptide does not is recorded as **template-informed**, not as de novo evidence.

### 2.5 Statistical treatment and known limits of the design

The five models produced by one AF3 job share a single seed and are **not independent biological replicates**. All ranges are therefore descriptive minima–maxima across models; exact permutation or sign-test quantities (for example the 5-vs-5 sign test in #25, p = 0.0625) are descriptive only. We do not pool models across papers into inferential statistics because jobs differ in sequence, template status and ligand content. Missing or non-public original statistics are reported as `[unverified]` and are not imputed. The corpus is not a random sample: 13 preprints from one pipeline form a convenience sample, and the audits were performed by a single author. Section 4.4 discusses these limits.

### 2.6 Data, code and reproducibility

The inventory and aggregate are byte-identical copies of `research/methodology-paper-13/{{corpus_13_inventory.csv, corpus_13_inventory.json, aggregate_stats.json}}`; the build scripts copy, validate and record their SHA-256. All tables in this manuscript are generated by `scripts/02_make_tables.py`; all five figures by `scripts/03_make_figures.py`; this document by `scripts/04_build_manuscript_md.py`; and the Korean typeset PDF by `scripts/06_build_ko_pdf.py`. Raw AF3 outputs of the audited preprints are not redistributed here; only summary numbers already published in those preprints and deposited in the inventory are used.

## 3. Results

### 3.1 Corpus composition and aggregate scale

The corpus contains **{S['corpus_count']} preprints covering {S['conjecture_count']} Conjectures**, with **13 latest Version DOIs and 13 Concept DOIs** (Table 1). Release dates are 2026-12-26 (3 preprints, all #292), 2026-12-27 (8 preprints) and 2026-12-28 (2 preprints). At the snapshot all 13 were listed as Publication/Preprint; all 13 `CITATION.cff` checks (version, date, DOI) matched the inventory.

AF3 was used by **{S['papers_with_af3']} of {S['corpus_count']} preprints** ({S['papers_with_af3'] * 100 // S['corpus_count']}%); the exception is 292-P2, a fine-mapping re-analysis of public GWAS summary statistics. Across the 12 AF3 preprints the reported totals are **{S['af3_jobs_sum']} jobs and {S['af3_models_sum']} models**; removing the single reused wild-type job (292-P3 reuses 292-P1 J1, 5 models) gives **{S['af3_jobs_unique']} unique jobs and {S['af3_models_unique']} unique models**. Per-preprint scale ranges from 2 jobs / 10 models (#170, #145) to 5 jobs / 25 models (#281, #25), with one preprint reporting no AF3 (Figure 1B–C, Table 1).

**Box 1. Verified headline totals and counting notes**

{t0}

**Table 1. The 13-preprint corpus (Concept DOI basis; generated from `data/corpus_13_inventory.json`)**

{t1}

Template-free status separates into **{len(S['template_free_full_papers'])} full template-free preprints (#279, #270)**, **{len(S['template_free_partial_papers'])} partial (#129, #282; one of three jobs template-free)**, **{len(S['template_on_only_papers'])} template-ON only**, and one with no AF3 (292-P2). Shuffle or scramble negative controls were run in **{len(S['shuffle_control_papers'])} preprints** (#25, #306, #170, #269, #270, #145, #129, #282); of these seven used composition-matched shuffles (with a hydropathy-matched second shuffle in #25) and #282 used a reversed-spacer guide. A prior-audit statement of zero prior audits was recorded in **{len(S['prior_audit_zero_papers'])} preprints** (scoped to the searched public indexes; X not searched); #281 and #25 recorded six prior teams [4,5], and the #292 trilogy cites one prior structural audit (Rodrigues, 2026-12-23, Zenodo 10.5281/zenodo.25575661) [16].

![Figure 1](figures/fig1_pipeline_and_corpus.png)

**Figure 1. Six-step audit SOP and corpus scale.** (A) The six-step protocol with stop/re-run gates. (B) Release timeline for the 13 preprints (bubble area proportional to AF3 models; × marks 0 models); colours indicate template-free status. (C) AF3 models per preprint with jobs/models labels; the corpus total is {S['af3_jobs_sum']} jobs / {S['af3_models_sum']} models (unique {S['af3_jobs_unique']} / {S['af3_models_unique']}). Source: `data/derived_metrics.json`.

### 3.2 Template circularity and chain identity

**Template circularity (F2).** An AFDB template audit was documented in 7 of the 12 AF3 preprints, partially in #306, and was absent from the earliest four template-ON preprints (292-P1, 292-P3, #281, #25; Figure 4A). **Circularity was found in {len(S['template_circular_papers'])} preprints**: #279 (AFDB templates 1TQ6, 4LV5, 3J8G, 2WJG), #270 (1ID3, 1U35, 5Z23, 2F8N), #129 (2DPM, 2G1P, 4RTQ, 1YF3) and #282 (1YWL, 1YD6, 1ZG2, 4XLG). In each of the two full template-free preprints (#279, #270) the AF3 re-run with `useStructureTemplate: false` was the response to that finding. One preprint, #145, provided a **non-circular control**: its AFDB templates were PPR-only (4M59, 4M57, 6ZM6, 6XYW, 6SGA, 6VFK) with no cyclase template, leaving the 2W01 Cya2 fold similarity (TM 0.759/0.776) non-circular. Three preprints (#170, #269, #306) had **template-informed positive controls** in which only the control peptide matched a template (#306 VidaL 6VGV/7CFV; #170 tag hits 6CGR/1RM8 and 1D5W/5NKZ/2MXZ; #269 sigma hits 6IN7/1OR7/5WUQ/6JCY). For the remaining four template-ON preprints no template-hit record exists (`audit_not_reported`), which is a reporting gap rather than evidence that templates were irrelevant.

**Chain identity (F3).** One preprint, #145, discovered and corrected a **chain mis-assignment**: the first parse followed input JSON order and called chain B RNA, whereas the output mmCIF showed A = protein, B = ATP, C = Mg1, D = Mg2, E = RNA; the sentence claiming that shuffling reversed the RNA-pair ipTM was deleted. Explicit output-mmCIF chain verification was documented in **{len(S['chain_verification_documented_papers'])} preprints (#145, #129, #282)**; in #282 the output chain order (A = protein, B = NTS DNA, C = TS DNA, D = sgRNA) differed from the input order (protein, RNA, DNA, DNA) and was verified across all 15 models. Two partial conventions were recorded: residue-number offsets in 292-P3 (ERp90 +27, ERFAD +26) and a pLDDT all-atom versus Cα convention correction in #269 (Table 3).

### 3.3 Shuffle controls and self-falsification

**Shuffle-persistent surface, pocket and contact geometry (F4).** Eight preprints ran a shuffle or scramble negative control. In **seven**, the shuffled or scrambled construct still occupied the same surface or pocket, or the same contact geometry was retained, even when its global confidence was lower (Figure 4B–C): #170 shuffled tag overlapped 51.6–71.0% of the native pocket (Jaccard 0.444–0.808); #145 shuffled RNA still bound the same PPR concave face (despite slightly lower interface ipTM, 0.82–0.87 vs 0.90–0.92) and the designed RNA sat in register k = +1; #269 scrambled sigma retained 127–199 contact pairs and 30–47 salt bridges with loop contact 2.26–2.96 Å; #282 scrambled guide grazed R395/E423 in 4/5 models at 2.12–4.72 Å; #306 scramble12 docked to the same β-sheet edge (ipTM 0.74–0.77) with catalytic geometry collapsed by 6–9 Å; #270 decoy made 59–121 non-specific contact pairs; and #25's hydropathy-matched shuffle reached ipTM 0.35/0.33/0.33 with 4/5 models in the same groove. The eighth, #129, was classified **borderline**: scrambled dsDNA collapsed (ipTM 0.12–0.14 vs operator 0.35–0.36), but operator-phosphate contacts of 0.61–1.33 Å expose a limitation of atom-distance metrics. Five of these eight preprints explicitly withdrew or downgraded a specificity claim (#25, #170, #145 among them; see Table 4).

**Self-falsification ledger (F6).** Across the corpus we curated **{S['self_falsification_items_total']} self-falsification items in {len(S['self_falsification_papers'])} preprints**; **{len(S['claim_withdrawal_papers'])} preprints explicitly withdrew or downgraded a hypothesis** (292-P1, 292-P3, #281, #25, #170, #145; Table 4, Figure 5B–C). The 23 items split into 14 items in those 6 claim-withdrawal preprints and 9 items in 5 further preprints that disclosed negative results or corrections without withdrawing a primary claim (#279, #269, #270, #129, #282); two preprints (292-P2, #306) have no ledger item. Representative withdrawals include #281 rejecting a 75-aa structural-domain deletion hypothesis and a functional-missense reading of 294S/296A, #25 withdrawing sequence-specific confidence separation after its hydropathy-matched shuffle, #170 withdrawing AF3 pocket-location specificity, #145 concluding that PPR-code sequence specificity was not established, 292-P1 replacing an Arg403 relay hypothesis with a buried polar loop staple, and 292-P3 self-falsifying a 3.7× effect-size paradox against GTEx v10 and INTERVAL eQTL scales.

![Figure 4](figures/fig4_template_and_shuffle.png)

**Figure 4. Template status and shuffle negative controls.** (A) Template-free status of the 13 preprints and template-audit outcome among the 12 AF3 preprints. (B) Outcome of the 8 shuffle/scramble controls: 7 retained the same surface, pocket or contact geometry; #129 is borderline. (C) Paired native versus shuffle/scramble ipTM ranges (5 models per job; one seed per job; descriptive only). Source: `data/derived_metrics.json`.

**Table 4. Self-falsification ledger: withdrawn claims and surviving claims (6 preprints with explicit withdrawal or downgrade; generated)**

{t4}

### 3.4 Confidence versus physical plausibility: `has_clash = 0.0` against sub-2 Å contacts

A direct inconsistency between AF3's summary flag and atomic geometry appears in **{len(S['has_clash_explicit_papers'])} preprints (explicit; {len(S['has_clash_explicit_papers'])}/12 AF3 preprints, 58%) plus one borderline preprint (#170, 1.62 Å; 8/12 = 67% including borderline)** (Figure 3, Table 3). In each explicit case the preprint itself records `has_clash = 0.0` (in the reported models) alongside a minimum heavy-atom distance below 2.0 Å: #281 0.32 Å (4 atom pairs <1.0 Å; 9 <1.5 Å; 857 complex model 3 at 0.72 Å), #145 0.47–1.64 Å (up to 39 pairs <2 Å), #269 0.52–1.94 Å (A–C up to 48 pairs), #282 0.56–1.61 Å (4–20 pairs per model; maximum 42 in the scrambled guide), #129 0.61–1.33 Å (5–11 pairs in operator jobs), #270 1.26–2.48 Å (sub-2 Å in 3/5 decoy models), and #25 1.79/1.83 Å. The corpus minimum is **0.32 Å (#281, 473-aa complex model 4)**. For #170 the 1.62 Å minimum appears in a table but the preprint does not name it as a clash anomaly, hence the borderline label. The practical rule is therefore not to treat `has_clash = 0.0` as "no clash": every report should state the minimum heavy-atom distance and sub-threshold pair counts, and external clash rescoring is still `[unverified]` in all preprints.

![Figure 3](figures/fig3_has_clash_paradox.png)

**Figure 3. `has_clash = 0.0` versus minimum heavy-atom distance.** (A) Minimum heavy-atom distance for the 7 explicit contradictions and the borderline #170, with the 2.0 Å threshold; annotations give the number of models in which `has_clash = 0.0` was reported. (B) Coverage among the 12 AF3 preprints: 7 explicit, 1 borderline, 4 not documented. (C) Reported sub-2.0 Å atom-pair counts. Source: `data/derived_metrics.json`, `tables/supp_table_s2_has_clash.csv`.

### 3.5 Identifier survival, reproduction gaps and reporting audits

**Deleted UniProt records (F1).** Nine UniProtKB accessions cited in four preprints are Inactive/DELETED: #170 (4: A0A7C5G353, D9PLQ0, A0A0Q9L7W7, A0A357KMR9), #269 (1: A0A1F6CQV8; UniParc UPI0008C55A8F, GenBank OGG51546.1), #270 (1: A0A1I2WKQ9; UniParc UPI0008EF530F, RefSeq WP_090445769.1), and #145 (3: A0A7W1BZL2, A0A7G9Z1B8, A0A8B3S473; recovered through UniParc/AFDB). Full records are in Supplement Table S1. In each case the preprint recovered the sequence via UniParc, GenBank/RefSeq or an AFDB model, which is exactly the identifier-survival step the SOP requires (Figure 5A).

Reproduction gaps without an identified error were also common: #170's "87 tagged genes" reproduced only as strict 51 / loose 69; #279 counted 54 bacterial PF05049 sequences where the conjecture stated 67; #269's paired sigma was absent from the original listing and recovered from GenBank; and #281 corrected two original-text errors (coordinates and a 473-aa isoform statement) and exposed a public SRL_932.fasta chimera. Large census statistics in several preprints (for example #279 GTDB census; #269 241 species/2,072 homologs; #270 94 relatives/66,725,340 AFDB chains; #306 195 groups; #145 metagenomic representatives; #282 33 fusions/68 loci) remain `[unverified]` because the underlying lists are not public.

**Reporting and version-control audit (Step 6).** All 13 packages contained the common file set (`MANUSCRIPT.md`, `MANUSCRIPT_KO.pdf`, `README.md`, `CITATION.cff`, `NOTICE.md`, `LICENSE`, `LICENSE-DATA`, `results/`, `scripts/`, `figures/`); 12 of 13 used a single `verified_numbers.json` (missing in #281, which uses per-phase JSON); all 13 cited ORCID 0009-0007-7658-6561; and all 13 were listed as Publication/Preprint at 2026-12-28 12:13 KST. Seven preprints had prepared but unsubmitted AF3 input files, which are reported separately from executed jobs.

![Figure 5](figures/fig5_database_and_falsification.png)

**Figure 5. Database records and self-falsification ledger.** (A) Deleted UniProt records by preprint (9 records in 4 preprints; accession strings from the inventory). (B) Self-falsification ledger items per preprint (23 items across 11 preprints; dark bars mark the 6 preprints with explicit claim withdrawal or downgrade). (C) Items split by claim-withdrawal status (14 items / 6 preprints vs 9 items / 5 preprints). Source: `data/derived_metrics.json`.

### 3.6 Failure-mode synthesis and protocol drift

**Table 3. Failure-mode taxonomy with corpus cases (generated from `data/derived_metrics.json`)**

{t3}

The 13 × 6 mapping (Figure 2A) shows that **12 of 13 preprints document at least one failure mode** (the exception is 292-P2, which ran no AF3 and had no documented case). By mode, documented / partial counts are: F1 {dm['taxonomy_counts'][0]['n_documented']} / {dm['taxonomy_counts'][0]['n_partial']}; F2 {dm['taxonomy_counts'][1]['n_documented']} / {dm['taxonomy_counts'][1]['n_partial']}; F3 {dm['taxonomy_counts'][2]['n_documented']} / {dm['taxonomy_counts'][2]['n_partial']}; F4 {dm['taxonomy_counts'][3]['n_documented']} / {dm['taxonomy_counts'][3]['n_partial']}; F5 {dm['taxonomy_counts'][4]['n_documented']} / {dm['taxonomy_counts'][4]['n_partial']}; F6 {dm['taxonomy_counts'][5]['n_documented']} / {dm['taxonomy_counts'][5]['n_partial']}. **Protocol drift** is visible in release order (Figure 2C): the earliest four template-ON preprints (292-P1, 292-P3, #281, #25) have no template-audit record; template-free re-runs begin with #279 and #270; and explicit chain verification steps were documented only after the #145 mis-assignment, in #129 and #282. These are not failures of the individual papers so much as evidence of a protocol that matured during the three-day corpus window—a finding that motivates retrospective audits of early preprints.

![Figure 2](figures/fig2_failure_mode_matrix.png)

**Figure 2. Failure-mode matrix and protocol drift.** (A) 13 preprints × 6 failure modes (● documented, ◐ partial or borderline, ○ not documented, — not applicable / no AF3); header gives documented (✓) and partial (◐) counts. (B) Preprints per failure mode. (C) Protocol drift across release order: template-audit documentation (upper lane) and chain-verification documentation (lower lane). Source: `data/derived_metrics.json`.

## 4. Discussion

### 4.1 Recording negative results is part of the protocol, not an appendix

The most distinctive feature of the corpus is not the number of failed expectations but the fact that failures were written down: 23 self-falsification items across 11 of 13 preprints, including six preprints that withdrew or downgraded a hypothesis in their own conclusions. In a research culture that rewards positive claims, a negative result is usually filed as "not supported" and buried. Here the negative results are load-bearing: a withdrawn claim tells the next auditor which tests were decisive. For example, #25's hydropathy-matched shuffle is the reason its original sequence-specificity claim was withdrawn; #170's 51.6–71.0% pocket overlap is the reason pocket-location specificity is no longer asserted; #145's chain correction is the reason a previously reported RNA-pair reversal was deleted. Encoding withdrawal and correction as a ledger (Table 4) turns them into reusable evidence rather than private embarrassment, and it lets the SOP's Step 5 gate act on them explicitly.

### 4.2 Generalizing the six failure modes

The six modes are likely to recur wherever AI-generated structural or genomic hypotheses are evaluated with the same tools that inspired them. (i) **Identifier loss** grows with time and database turnover; any accession older than a few releases should be tested for Inactive/DELETED status before structural modelling. (ii) **Template circularity** is intrinsic to AlphaFold DB models whose templates come from the same protein family; a template-free re-run should be mandatory before a fold-similarity claim is counted as independent support. (iii) **Chain mis-assignment** is a software-level illusion that a one-line assertion on output mmCIF sequences and token counts would eliminate. (iv) **Shuffle-persistent surface geometry** shows that lower ipTM for a shuffled control is not by itself evidence of sequence specificity: the control must be asked whether it still occupies the same pocket, and whether catalytic geometry is reproduced. (v) **The `has_clash = 0.0` paradox** is a reminder that a summary flag is not a physical validity check; the minimum heavy-atom distance and sub-threshold pair counts belong in every AF3 report. (vi) **Self-falsification** is the meta-failure mode that detects the others; a corpus without it should be treated with suspicion rather than admiration. These categories are descriptive and should not be read as a claim that every AF3 study suffers from all six; we report only what was documented in this corpus.

### 4.3 Protocol drift and the case for retrospective audit

The earliest four template-ON preprints (292-P1, 292-P3, #281, #25) lack a template-hit record, and chain verification was documented explicitly only after the #145 mis-assignment. This drift suggests that audit protocols improve through exposure and do not arise fully formed. The practical response is twofold: audit reports should record the protocol version used, and older preprints should be scheduled for a low-cost retrospective audit of the newly added steps (template-hit check, chain assertion, sub-2.0 Å scan). A corpus that is transparent about its own protocol drift is easier to repair than one that presents every preprint as if it had followed the same SOP from the beginning.

### 4.4 Limitations and honest audit, including initial 4-paper protocol drift

This study has substantial limitations. **(1) Single auditor and same pipeline.** All 13 audited preprints came from one one-person analysis pipeline and were re-analyzed by a single author; the corpus is not a random sample and may over-represent the author's own conventions. **(2) No wet-lab evidence.** Every audited hypothesis and every audit conclusion is computational; none has been peer reviewed, and negative AF3 results do not prove that a binding or catalytic activity is absent. **(3) Single-seed jobs.** Five models per job are not independent replicates; all ranges are descriptive. **(4) Unverified original statistics and prior-audit scope.** Large census counts in the audited preprints remain `[unverified]`; "0 prior audits" statements are scoped to the public indexes searched on 2026-12-27–28 and X was not searched; they are not priority claims. **(5) Protocol drift and missing records.** The first four template-ON preprints have no template-audit record; explicit mmCIF chain verification is documented in only three preprints; external clash rescoring was not performed. We report these as `audit_not_reported` and `[unverified]` rather than assuming they did not matter. **(6) Snapshot.** Counts are fixed at the {SNAP} snapshot; if any of the 13 repositories changes after that time, the inventory must be regenerated. **(7) Our own taxonomy is curated.** The 13×6 matrix was assembled from the documented texts; a different curator might code borderline cases differently. We mitigated this by (a) separating explicit from borderline, (b) publishing the raw inventory and derived metrics as CSV/JSON, and (c) generating every table and figure from those files. **(8) The taxonomy may not generalize.** Six modes were derived from these 13 preprints; they are a starting checklist, not a complete ontology of errors in AI-assisted biology.

### 4.5 Checklist for editors, reviewers and platforms

For a conjecture or preprint that relies on structure prediction, we recommend six questions. (1) Was a scoped prior-audit search performed and recorded? (2) Can every original number be recomputed from a public record, and are cited accessions live (or recovered via UniParc/GenBank)? (3) Were Fold templates checked for homology to the claimed fold, and was a template-free re-run performed if they were? (4) Were output chain identities verified from mmCIF rather than assumed from input order? (5) Were composition- or hydropathy-matched negative controls run, did they occupy the same pocket or surface, and does the report state minimum heavy-atom distances rather than `has_clash = 0.0` alone? (6) Does the changelog record corrections, and does the conclusion distinguish what survived from what was withdrawn? A "no" to any of these is not necessarily a reason to reject a preprint, but it should be visible to the reader.

## 5. Conclusion

From 13 preprints covering 11 Claude Conjectures, we extracted a six-step audit SOP, a six-mode failure taxonomy, and a reproducible quantitative corpus record: 13 preprints, 11 Conjectures, 43 AF3 jobs and 215 models (42 unique jobs, 210 unique models), 9 deleted UniProt records in 4 preprints, 4 circular templates plus 3 template-informed controls, 1 corrected chain mis-assignment, 8 shuffle controls (7 showing persistent surface/pocket geometry), 7 explicit plus 1 borderline `has_clash` contradictions, and 23 self-falsification ledger items in 11 preprints including 6 preprints that withdrew or downgraded a claim. The reusable object is the protocol and ledger, not the specific verdicts: each judgment is tied to a public record, a versioned file, and a stated gate. The corpus is small, single-auditor and entirely computational; it is offered as a starting point for a shared auditing practice, not as experimental proof or a priority claim.

## Data and Code Availability

The complete package is `publish/ai-conjecture-audit-methodology/` (Version 1.0.0, 2026-12-28). It contains `data/corpus_13_inventory.{{csv,json}}`, `data/aggregate_stats.json`, `data/derived_metrics.json`, `data/appendix_queue.json`, `tables/` (generated CSV and Markdown tables), `figures/` (5 figures at 300 dpi in PNG and PDF), `scripts/` (data preparation, metric derivation, table and figure generation, manuscript and PDF builders, QA), `MANUSCRIPT.md`, `MANUSCRIPT_KO.pdf`, `README.md`, `CITATION.cff`, `NOTICE.md`, `LICENSE`, `LICENSE-DATA`, `QA_CHECKLIST.md`, and `sha256_manifest.txt`. All corpus numbers trace to the 13 audited preprints [1]–[13] and their public DOIs; no raw AF3 coordinates or PAE matrices are redistributed. Code and documentation are released under CC BY 4.0 (`LICENSE`); the derived data record is released under CC BY 4.0 (`LICENSE-DATA`).

## Author contributions, competing interests and funding

**Author contributions:** Sole author: study design, corpus curation, analysis, figures, manuscript. **Competing interests:** None declared. **Funding:** None.

## References

### Audited corpus (13 preprints; exact Version and Concept DOIs)

{refs_block}

### Other references

[14] Abramson, J. et al. Accurate structure prediction of biomolecular interactions with AlphaFold 3. *Nature* **630**, 493–500 (2024).

[15] Anthropic. *Claude Conjectures* platform. <https://conjectures.claude.com/> (platform snapshot accessed 2026-12-28 KST).

[16] Rodrigues. Prior structural audit of Claude Conjecture #292. Zenodo (2026-12-23). doi:10.5281/zenodo.25575661 (cited in the #292 trilogy).

[17] Google DeepMind / Isomorphic Labs. *AlphaFold Server Output Terms of Use*. <https://alphafoldserver.com/output-terms> (accessed 2026-12-28).

[18] UniProt Consortium. UniProtKB / UniParc database records. <https://www.uniprot.org/> (accessed 2026-12-27–28); NCBI GenBank/RefSeq; AlphaFold DB v6; RCSB PDB; Pfam.

## Appendix A. Future queue (v1.1 expansion candidates; excluded from corpus totals)

The six candidates below have no preprint DOI and are **not** included in any corpus total, table, or figure in this paper (13 preprints / 11 Conjectures / 43 jobs / 215 models; 9 deleted UniProt records; 7 explicit + 1 borderline `has_clash` contradiction; 8 shuffle controls; 6 claim-withdrawal preprints). They are listed for a future v1.1 only after the gate criteria in the source blueprint (AF3 completion, Phase 1 reproduction, public package and DOI, ledger compatibility, taxonomy unchanged) are met.

{appendix_table}

---

*End of manuscript · 업데이트: {BUILT} · Gilboda, Ph.D. · ORCID 0009-0007-7658-6561 · Version 1.0.0 · 2026-12-28*
"""
    (PKG / "MANUSCRIPT.md").write_text(md, encoding="utf-8")
    words = len(re.findall(r"\b[\w#@./-]+\b", md))
    print("wrote MANUSCRIPT.md  bytes=", len(md.encode("utf-8")), "approx words=", words)


if __name__ == "__main__":
    import re
    main()
