# AI-generated conjecture audit methodology — a 13-preprint protocol, failure-mode taxonomy, and corpus (v1.0.0)

**업데이트: 2026-12-28 13:16 KST** · **Version 1.0.0** · **Release date: 2026-12-28** · **Resource type: Preprint (computational; not peer reviewed; no wet-lab data)**
**Author:** Gilboda, Ph.D. · ORCID [0009-0007-7658-6561](https://orcid.org/0009-0007-7658-6561) · `@gilboda1`
**Corpus snapshot:** 2026-12-28 12:23 KST
**Licence:** text, tables, figures and documentation CC BY 4.0 (`LICENSE`); derived data record CC BY 4.0 (`LICENSE-DATA`)
**English manuscript:** [`MANUSCRIPT.md`](MANUSCRIPT.md) · **Korean typeset PDF:** [`MANUSCRIPT_KO.pdf`](MANUSCRIPT_KO.pdf) · **Audit notice:** [`NOTICE.md`](NOTICE.md) · **QA checklist:** [`QA_CHECKLIST.md`](QA_CHECKLIST.md)

> This package consolidates the methodology extracted from **13 audited preprints (11 Claude Conjectures)** released 2026-12-26 to 2026-12-28. It contains no new wet-lab data and no new AlphaFold Server jobs. Every count below is generated from `data/corpus_13_inventory.json` and `data/aggregate_stats.json` by the scripts in `scripts/`.

---

## 1. What this package is (and is not)

This is a **methodology preprint and reproducibility package**: a six-step audit SOP, a six-mode failure taxonomy, a quantitative corpus record, and a self-falsification ledger, derived from a complete re-verification of 13 published preprints [1]–[13].

**It is NOT:** a priority claim (0-prior-audit statements are scoped to searched public indexes on stated dates; X was not searched); an experimental validation; a claim that AF3 confidence is binding affinity or catalysis; a re-analysis of raw AF3 coordinates (none are redistributed here); or a replacement for the 13 audited preprints. See `NOTICE.md` §5 and `MANUSCRIPT.md` §4.4.

## 2. Verified headline totals (generated from `data/aggregate_stats.json`)

| Metric | Value | Note |
|---|---|---|
| Preprints (Concept DOI basis) | 13 | 11 Conjectures; 13 latest Version DOIs + 13 Concept DOIs; 13/13 Publication/Preprint at snapshot |
| Conjecture IDs in corpus | 11 | 292 is split into 3 preprints (292-P1, 292-P2, 292-P3) |
| Preprints with AF3 | 12 | 292-P2 has no AF3 (public GWAS summary-statistic re-analysis) |
| AF3 jobs (sum / unique) | 43 / 42 | 292-P3 WT 5 models reuse 292-P1 J1 |
| AF3 models (sum / unique) | 215 / 210 | 5 models per job; unique excludes the reused WT job |
| Template-free (full / partial / ON only) | 2 / 2 / 8 | full: #279, #270; partial: #129, #282 |
| Template-audit not reported (ON only) | 4 | 292-P1, 292-P3, #281, #25 |
| AFDB template circularity detected | 4 | #279, #270, #129, #282; non-circular control #145 (1); template-informed controls #170, #269, #306 (3) |
| Shuffle / scramble negative controls | 8 | 7 retained same surface/pocket/contact; borderline #129 (1) |
| Deleted (Inactive/DELETED) UniProt records | 9 | #170 4, #269 1, #270 1, #145 3 |
| has_clash=0.0 vs <2.0 Å (explicit / borderline) | 7 / 1 | minimum 0.32 Å (#281); borderline #170 1.62 Å |
| Self-falsification items (curated ledger) | 23 | 11 preprints; explicit claim withdrawal/downgrade in 6 |
| Prior-audit zero statement (scoped) | 8 | not a priority claim; X not searched; 2 preprints record 6 prior teams (#281, #25) |

## 3. Files

| Path | What it is |
|---|---|
| `MANUSCRIPT.md` | English preprint (abstract, introduction, methods, results, discussion, limitations, Appendix A, references with 13 Version + Concept DOIs) |
| `MANUSCRIPT_KO.pdf` | Korean typeset preprint PDF with cover, document-info table, five 300-dpi figures, 13-preprint summary table, references, header/footer and update stamps |
| `README.md` · `CITATION.cff` · `NOTICE.md` · `LICENSE` · `LICENSE-DATA` | package metadata, citation, attribution, licence |
| `data/corpus_13_inventory.csv` · `.json` | 13-row corpus inventory (byte-identical copy of `research/methodology-paper-13/`) |
| `data/aggregate_stats.json` | verified aggregate totals and counting rules (byte-identical copy) |
| `data/derived_metrics.json` | derived taxonomy matrix, template outcomes, minimum distances, shuffle outcomes, protocol-drift lanes |
| `data/appendix_queue.json` | Appendix A future queue (6 candidates; excluded from all corpus totals) |
| `data/build_meta.json` | build timestamp, version, SHA-256 of the copied source files |
| `tables/table0_headline.md` · `table1_corpus.{md,csv}` · `table2_sop.{md,csv}` · `table3_failure_modes.{md,csv}` · `table4_self_falsification.{md,csv}` | generated tables (Markdown + CSV) |
| `tables/supp_table_s1_deleted_uniprot.csv` · `supp_table_s2_has_clash.csv` | supplementary tables (9 deleted UniProt records; 8 has_clash entries) |
| `figures/fig1_pipeline_and_corpus.{png,pdf}` | six-step SOP + timeline + AF3 scale |
| `figures/fig2_failure_mode_matrix.{png,pdf}` | 13 × 6 failure-mode matrix, counts, protocol drift |
| `figures/fig3_has_clash_paradox.{png,pdf}` | `has_clash = 0.0` vs minimum heavy-atom distance (<2.0 Å threshold) |
| `figures/fig4_template_and_shuffle.{png,pdf}` | template status/audit outcome + 8 shuffle controls paired ipTM |
| `figures/fig5_database_and_falsification.{png,pdf}` | 9 deleted UniProt records + 23 self-falsification items |
| `scripts/00_prepare_data.py` … `06_qa_check.py` | complete rebuild pipeline (see `scripts/README.md`) |
| `QA_CHECKLIST.md` · `sha256_manifest.txt` | QA results and SHA-256 manifest of all package files |

## 4. Reproduce

```bash
cd publish/ai-conjecture-audit-methodology
python3 scripts/00_prepare_data.py          # copy source inventory, record build timestamp
python3 scripts/01_build_derived_metrics.py # validate and build derived metrics / Appendix A
python3 scripts/02_make_tables.py           # generate all tables (Markdown + CSV)
python3 scripts/03_make_figures.py          # generate Figures 1-5 at 300 dpi (PNG + PDF)
python3 scripts/04_build_manuscript_md.py   # assemble MANUSCRIPT.md
python3 scripts/05_build_package_docs.py    # README, CITATION.cff, NOTICE, licences
python3 scripts/06_build_ko_pdf.py          # build MANUSCRIPT_KO.pdf (ReportLab)
python3 scripts/07_qa_check.py              # grep checks, PDF checks, SHA-256 manifest
```

Dependencies: Python 3.12, numpy, pandas, matplotlib, reportlab, PyMuPDF, Pillow, PyYAML (`requirements.txt`).

## 5. The 13 audited preprints — exact Version and Concept DOIs

| # | Paper | Ver | Version DOI | Concept DOI | Released | Repository |
|---|---|---|---|---|---|---|
| 1 | `292-P1` | 1.3 | [10.5281/zenodo.25646247](https://doi.org/10.5281/zenodo.25646247) | [10.5281/zenodo.25646246](https://doi.org/10.5281/zenodo.25646246) | 2026-12-26 | [erfad-6bt-holo-audit](https://github.com/jacobach5025-blip/erfad-6bt-holo-audit) |
| 2 | `292-P2` | 1.0.0 | [10.5281/zenodo.25647942](https://doi.org/10.5281/zenodo.25647942) | [10.5281/zenodo.25647941](https://doi.org/10.5281/zenodo.25647941) | 2026-12-26 | [ero1a-txndc16-6bt-finemapping](https://github.com/jacobach5025-blip/ero1a-txndc16-6bt-finemapping) |
| 3 | `292-P3` | 1.3.0 | [10.5281/zenodo.25652888](https://doi.org/10.5281/zenodo.25652888) | [10.5281/zenodo.25649770](https://doi.org/10.5281/zenodo.25649770) | 2026-12-26 | [erp90-6bt-variant-mechanisms](https://github.com/jacobach5025-blip/erp90-6bt-variant-mechanisms) |
| 4 | `281` | 1.1.0 | [10.5281/zenodo.25672992](https://doi.org/10.5281/zenodo.25672992) | [10.5281/zenodo.25672294](https://doi.org/10.5281/zenodo.25672294) | 2026-12-27 | [srl-281-haplotype-audit](https://github.com/jacobach5025-blip/srl-281-haplotype-audit) |
| 5 | `25` | 1.1.0 | [10.5281/zenodo.25675323](https://doi.org/10.5281/zenodo.25675323) | [10.5281/zenodo.25674650](https://doi.org/10.5281/zenodo.25674650) | 2026-12-27 | [linc03112-25-serca2-dhrsx-audit](https://github.com/jacobach5025-blip/linc03112-25-serca2-dhrsx-audit) |
| 6 | `306` | 1.0.0 | [10.5281/zenodo.25675977](https://doi.org/10.5281/zenodo.25675977) | [10.5281/zenodo.25675976](https://doi.org/10.5281/zenodo.25675976) | 2026-12-27 | [karl1-306-mini-intein-audit](https://github.com/jacobach5025-blip/karl1-306-mini-intein-audit) |
| 7 | `170` | 1.0.0 | [10.5281/zenodo.25676541](https://doi.org/10.5281/zenodo.25676541) | [10.5281/zenodo.25676540](https://doi.org/10.5281/zenodo.25676540) | 2026-12-27 | [socket170-jelly-roll-audit](https://github.com/jacobach5025-blip/socket170-jelly-roll-audit) |
| 8 | `279` | 1.0.0 | [10.5281/zenodo.25677014](https://doi.org/10.5281/zenodo.25677014) | [10.5281/zenodo.25677013](https://doi.org/10.5281/zenodo.25677013) | 2026-12-27 | [irg279-bacterial-irg-audit](https://github.com/jacobach5025-blip/irg279-bacterial-irg-audit) |
| 9 | `269` | 1.1.0 | [10.5281/zenodo.25678426](https://doi.org/10.5281/zenodo.25678426) | [10.5281/zenodo.25677121](https://doi.org/10.5281/zenodo.25677121) | 2026-12-27 | [minirnap269-sigma-audit](https://github.com/jacobach5025-blip/minirnap269-sigma-audit) |
| 10 | `270` | 1.0.0 | [10.5281/zenodo.25679399](https://doi.org/10.5281/zenodo.25679399) | [10.5281/zenodo.25679398](https://doi.org/10.5281/zenodo.25679398) | 2026-12-27 | [cis270-bacterial-h2a-audit](https://github.com/jacobach5025-blip/cis270-bacterial-h2a-audit) |
| 11 | `145` | 1.0.0 | [10.5281/zenodo.25695859](https://doi.org/10.5281/zenodo.25695859) | [10.5281/zenodo.25695858](https://doi.org/10.5281/zenodo.25695858) | 2026-12-27 | [ppr145-cyclase-audit](https://github.com/jacobach5025-blip/ppr145-cyclase-audit) |
| 12 | `129` | 1.0.0 | [10.5281/zenodo.25703264](https://doi.org/10.5281/zenodo.25703264) | [10.5281/zenodo.25703263](https://doi.org/10.5281/zenodo.25703263) | 2026-12-28 | [upf31-129-audit](https://github.com/jacobach5025-blip/upf31-129-audit) |
| 13 | `282` | 1.0.0 | [10.5281/zenodo.25703811](https://doi.org/10.5281/zenodo.25703811) | [10.5281/zenodo.25703810](https://doi.org/10.5281/zenodo.25703810) | 2026-12-28 | [cas12f-giyyig-282-audit](https://github.com/jacobach5025-blip/cas12f-giyyig-282-audit) |

Total: 13 latest Version DOIs and 13 Concept DOIs; 13/13 Publication/Preprint at the 2026-12-28 12:23 KST snapshot.

## 6. Citation and licence

Cite this package as: **Gilboda, Ph.D. (2026). *Independent Computational Auditing of AI-Generated Biological Conjectures: A 13-Preprint Protocol, Failure-Mode Taxonomy, and Corpus.* Version 1.0.0, 2026-12-28.** See `CITATION.cff` for machine-readable metadata and the 13 audited preprints. When using the corpus, also cite the underlying preprints [1]–[13] using the Version DOI (this version) or Concept DOI (latest version) listed above.

Licence: CC BY 4.0 (`LICENSE`, `LICENSE-DATA`). AF3-derived summary metrics reported in the audited preprints remain subject to the AlphaFold Server Output Terms of Use (see `NOTICE.md` §4).
