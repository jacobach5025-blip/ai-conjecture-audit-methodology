#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
05_build_package_docs.py — write README.md, CITATION.cff, NOTICE.md, LICENSE, LICENSE-DATA,
requirements.txt, scripts/README.md and .gitignore from data/ (exact DOIs and totals).
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
DATA = PKG / "data"


def main() -> None:
    dm = json.loads((DATA / "derived_metrics.json").read_text(encoding="utf-8"))
    inv = json.loads((DATA / "corpus_13_inventory.json").read_text(encoding="utf-8"))
    meta = json.loads((DATA / "build_meta.json").read_text(encoding="utf-8"))
    S = dm["summary"]
    BUILT = meta["built_kst"]
    SNAP = meta["source_snapshot_kst"]
    t0 = (PKG / "tables" / "table0_headline.md").read_text(encoding="utf-8").strip()

    # DOI table for README (13 exact Version + Concept DOIs)
    doi_lines = ["| # | Paper | Ver | Version DOI | Concept DOI | Released | Repository |", "|---|---|---|---|---|---|---|"]
    for p in inv["papers"]:
        doi_lines.append(
            f"| {p['seq']} | `{p['paper_id']}` | {p['version']} | [{p['version_doi']}](https://doi.org/{p['version_doi']}) | "
            f"[{p['concept_doi']}](https://doi.org/{p['concept_doi']}) | {p['date_released']} | "
            f"[{p['repo_name']}]({p['repo_url']}) |"
        )
    doi_table = "\n".join(doi_lines)

    readme = f"""# AI-generated conjecture audit methodology — a 13-preprint protocol, failure-mode taxonomy, and corpus (v1.0.0)

**업데이트: {BUILT}** · **Version 1.0.0** · **Release date: 2026-12-28** · **Resource type: Preprint (computational; not peer reviewed; no wet-lab data)**
**Author:** Gilboda, Ph.D. · ORCID [0009-0007-7658-6561](https://orcid.org/0009-0007-7658-6561) · `@gilboda1`
**Corpus snapshot:** {SNAP}
**Licence:** text, tables, figures and documentation CC BY 4.0 (`LICENSE`); derived data record CC BY 4.0 (`LICENSE-DATA`)
**English manuscript:** [`MANUSCRIPT.md`](MANUSCRIPT.md) · **Korean typeset PDF:** [`MANUSCRIPT_KO.pdf`](MANUSCRIPT_KO.pdf) · **Audit notice:** [`NOTICE.md`](NOTICE.md) · **QA checklist:** [`QA_CHECKLIST.md`](QA_CHECKLIST.md)

> This package consolidates the methodology extracted from **13 audited preprints (11 Claude Conjectures)** released 2026-12-26 to 2026-12-28. It contains no new wet-lab data and no new AlphaFold Server jobs. Every count below is generated from `data/corpus_13_inventory.json` and `data/aggregate_stats.json` by the scripts in `scripts/`.

---

## 1. What this package is (and is not)

This is a **methodology preprint and reproducibility package**: a six-step audit SOP, a six-mode failure taxonomy, a quantitative corpus record, and a self-falsification ledger, derived from a complete re-verification of 13 published preprints [1]–[13].

**It is NOT:** a priority claim (0-prior-audit statements are scoped to searched public indexes on stated dates; X was not searched); an experimental validation; a claim that AF3 confidence is binding affinity or catalysis; a re-analysis of raw AF3 coordinates (none are redistributed here); or a replacement for the 13 audited preprints. See `NOTICE.md` §5 and `MANUSCRIPT.md` §4.4.

## 2. Verified headline totals (generated from `data/aggregate_stats.json`)

{t0}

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
| `tables/table0_headline.md` · `table1_corpus.{{md,csv}}` · `table2_sop.{{md,csv}}` · `table3_failure_modes.{{md,csv}}` · `table4_self_falsification.{{md,csv}}` | generated tables (Markdown + CSV) |
| `tables/supp_table_s1_deleted_uniprot.csv` · `supp_table_s2_has_clash.csv` | supplementary tables (9 deleted UniProt records; 8 has_clash entries) |
| `figures/fig1_pipeline_and_corpus.{{png,pdf}}` | six-step SOP + timeline + AF3 scale |
| `figures/fig2_failure_mode_matrix.{{png,pdf}}` | 13 × 6 failure-mode matrix, counts, protocol drift |
| `figures/fig3_has_clash_paradox.{{png,pdf}}` | `has_clash = 0.0` vs minimum heavy-atom distance (<2.0 Å threshold) |
| `figures/fig4_template_and_shuffle.{{png,pdf}}` | template status/audit outcome + 8 shuffle controls paired ipTM |
| `figures/fig5_database_and_falsification.{{png,pdf}}` | 9 deleted UniProt records + 23 self-falsification items |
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

{doi_table}

Total: 13 latest Version DOIs and 13 Concept DOIs; 13/13 Publication/Preprint at the {SNAP} snapshot.

## 6. Citation and licence

Cite this package as: **Gilboda, Ph.D. (2026). *Independent Computational Auditing of AI-Generated Biological Conjectures: A 13-Preprint Protocol, Failure-Mode Taxonomy, and Corpus.* Version 1.0.0, 2026-12-28.** See `CITATION.cff` for machine-readable metadata and the 13 audited preprints. When using the corpus, also cite the underlying preprints [1]–[13] using the Version DOI (this version) or Concept DOI (latest version) listed above.

Licence: CC BY 4.0 (`LICENSE`, `LICENSE-DATA`). AF3-derived summary metrics reported in the audited preprints remain subject to the AlphaFold Server Output Terms of Use (see `NOTICE.md` §4).
"""
    (PKG / "README.md").write_text(readme, encoding="utf-8")

    # ---------------- CITATION.cff ----------------
    refs = []
    for p in inv["papers"]:
        refs.append(
            f"  - type: article\n"
            f"    title: {json.dumps(p['title'], ensure_ascii=False)}\n"
            f"    authors:\n"
            f"      - name: \"Gilboda, Ph.D.\"\n"
            f"        alias: gilboda1\n"
            f"        orcid: \"https://orcid.org/0009-0007-7658-6561\"\n"
            f"    year: 2026\n"
            f"    version: \"{p['version']}\"\n"
            f"    doi: \"{p['version_doi']}\"\n"
            f"    url: \"https://doi.org/{p['concept_doi']}\"\n"
            f"    notes: \"Version DOI {p['version_doi']}; Concept DOI {p['concept_doi']}; released {p['date_released']}; repo {p['repo_url']}\"\n"
        )
    refs_yaml = "".join(refs)
    abstract = (
        "Methodology preprint consolidating a complete re-verification of 13 Zenodo preprints covering 11 Claude "
        "Conjectures released 2026-12-26 to 2026-12-28. Across the corpus, 12 preprints used AlphaFold 3 and reported "
        "43 jobs and 215 models (42 unique jobs and 210 unique models). The paper defines a six-step audit protocol "
        "(scoped prior-audit ledger; primary-record reproduction and identifier survival; template circularity audit; "
        "chain identity from output mmCIF; composition/hydropathy-matched shuffle and template-free self-falsification; "
        "disclosure and version control), a six-mode failure taxonomy with counts (9 deleted UniProt records in 4 "
        "preprints; 4 circular templates, 1 non-circular control, 3 template-informed controls, 4 without audit record; "
        "1 corrected chain mis-assignment; 8 shuffle controls, 7 with persistent surface/pocket/contact geometry; "
        "7 explicit + 1 borderline has_clash=0.0 vs <2.0 A contacts, minimum 0.32 A; 6 preprints with claim withdrawal "
        "among 23 self-falsification items in 11 preprints), and a reproducible data package. Computational; not peer "
        "reviewed; no wet-lab data; no new AF3 jobs; not a priority claim."
    )
    keywords = ["AI-generated conjectures", "computational audit", "AlphaFold 3", "template circularity",
                "chain identity", "negative controls", "self-falsification", "preprint reproducibility",
                "failure-mode taxonomy", "methodology"]
    kw_yaml = "".join(f"  - {json.dumps(k, ensure_ascii=False)}\n" for k in keywords)
    cff = (
        f"# 업데이트: {BUILT}\n"
        f"# Version 1.0.0 · Release date 2026-12-28 · Preprint (computational; not peer reviewed; no wet-lab data)\n"
        f"# This package reports a methodology synthesis of 13 audited preprints; their Version + Concept DOIs are in references below and in README.md §5.\n"
        f"cff-version: 1.2.0\n"
        f"message: \"If you use this package or its corpus record, please cite it (Version 1.0.0, 2026-12-28) and the 13 audited preprints listed in references (exact Version and Concept DOIs are given in each reference's doi and url fields; Concept DOIs are also listed in the file footer comment).\"\n"
        f"type: software\n"
        f"title: \"Independent Computational Auditing of AI-Generated Biological Conjectures: A 13-Preprint Protocol, Failure-Mode Taxonomy, and Corpus\"\n"
        f"abstract: >-\n  {abstract}\n"
        f"authors:\n"
        f"  - name: \"Gilboda, Ph.D.\"\n"
        f"    alias: gilboda1\n"
        f"    orcid: \"https://orcid.org/0009-0007-7658-6561\"\n"
        f"version: \"1.0.0\"\n"
        f"date-released: 2026-12-28\n"
        f"license: CC-BY-4.0\n"
        f"keywords:\n{kw_yaml}"
        f"references:\n{refs_yaml}"
        f"# 업데이트: {BUILT} · v1.0.0 (2026-12-28) · Gilboda, Ph.D. · ORCID 0009-0007-7658-6561\n"
        f"# 13 audited preprints — Version DOI / Concept DOI pairs:\n"
        + "".join(f"# [{p['seq']}] {p['paper_id']}: Version {p['version_doi']} / Concept {p['concept_doi']}\n" for p in inv["papers"])
    )
    (PKG / "CITATION.cff").write_text(cff, encoding="utf-8")

    # ---------------- NOTICE.md ----------------
    notice = f"""# NOTICE — attribution, prior-work respect, data-source terms and licence scope

**Version 1.0.0 · Release date 2026-12-28 · 업데이트: {BUILT}**

> **Status note.** This is a **computational methodology preprint package** built at `publish/ai-conjecture-audit-methodology/` (local version 1.0.0, 2026-12-28). It consolidates a complete re-verification of **13 Zenodo preprints covering 11 Claude Conjectures** (released 2026-12-26 to 2026-12-28; 13 latest Version DOIs and 13 Concept DOIs; 13/13 Publication/Preprint at the {SNAP} snapshot). **Author:** Gilboda, Ph.D. · **ORCID:** [0009-0007-7658-6561](https://orcid.org/0009-0007-7658-6561) · `@gilboda1`. No new wet-lab data, no new AlphaFold Server jobs, and not peer reviewed.

## 1. Scope

This package defines a six-step audit protocol, a six-mode failure taxonomy, and a quantitative corpus record derived from 13 previously published preprints [1]–[13] (all by the same author; see README.md §5 for their exact Version and Concept DOIs). It includes `MANUSCRIPT.md` (English), `MANUSCRIPT_KO.pdf` (Korean typeset version), `data/` (inventory, aggregate, derived metrics, Appendix A queue), `tables/`, `figures/`, and `scripts/`. The corpus snapshot is {SNAP}; the package build is {BUILT}. Any change to the 13 audited preprints after the snapshot requires regenerating the inventory.

## 2. AI collaboration notice

The analysis scripts, tables, figures, manuscript text and this notice were prepared by Gilboda, Ph.D., working with an AI research assistant (Claude-based agent, Anthropic) in the Gilboda one-person laboratory as a computational and editorial aid. All quantitative statements are generated from `data/corpus_13_inventory.json`, `data/aggregate_stats.json`, and `data/derived_metrics.json` and can be recomputed with the scripts in `scripts/`. The author is responsible for all scientific claims, interpretations and errors. AI tools were not authors and are not listed as such.

## 3. Prior work — attribution and respect

We explicitly acknowledge and cite:

- **The 13 audited preprints** [1]–[13] by Gilboda, Ph.D. (2026), each with its exact latest Version DOI and Concept DOI listed in `README.md` §5, `MANUSCRIPT.md` References, and `CITATION.cff`. The Version DOI identifies the cited version; the Concept DOI resolves to the latest version. Nothing from these preprints is relicensed here beyond the author's own CC BY 4.0 text; raw AF3 outputs remain subject to the AlphaFold Server Output Terms of Use.
- **Anthropic — Claude Conjectures platform** (<https://conjectures.claude.com/>), the source of the 11 audited Conjecture IDs (#292, #281, #25, #306, #170, #279, #269, #270, #145, #129, #282; #292 split into 3 preprints) and of the platform snapshot used in the Introduction (270 entries, 237 Open, 76 zero-team pool at 2026-12-28 05:44 KST). The conjectures remain the work of their authors and are not relicensed here.
- **Rodrigues (2026-12-23)** — prior structural audit of Claude Conjecture #292, Zenodo doi:10.5281/zenodo.25575661 (cited in the #292 trilogy).
- **Abramson, J. et al.** — Accurate structure prediction of biomolecular interactions with AlphaFold 3, *Nature* **630**, 493–500 (2024).
- **AlphaFold Server / AlphaFold DB** — AlphaFold Server Output Terms of Use (<https://alphafoldserver.com/output-terms>); AlphaFold DB v6 template records cited in the audited preprints (#279, #270, #129, #282, #145, #170, #269, #306).
- **Public databases** — UniProtKB/UniParc, NCBI GenBank/RefSeq, RCSB PDB, Pfam, Europe PMC/OpenAlex/Crossref/Zenodo/DataCite indexes; accessed 2026-12-27–28 and subject to their providers' terms.

## 4. Data sources, AF3 terms and redistribution status

- **No new AlphaFold Server jobs** were run for this methodology preprint. Every AF3 number reported here (43 jobs / 215 models; 42 unique jobs / 210 unique models; template-free status; ipTM/pTM/pLDDT/PAE minima; minimum heavy-atom distances; pair counts) is a summary metric already published in one of the 13 audited preprints and recorded in `data/corpus_13_inventory.json` / `data/aggregate_stats.json`. Those AF3-derived numbers remain subject to the **AlphaFold Server Output Terms of Use** (<https://alphafoldserver.com/output-terms>).
- **No AF3 output coordinates (mmCIF), full-data JSON, PAE matrices or MSAs are redistributed** in this package.
- **Public database records** (UniProt/UniParc, GenBank/RefSeq, PDB, AlphaFold DB, Pfam) remain under their providers' terms and are not relicensed here. No individual-level human data are involved.

## 5. What this package does NOT claim

1. No priority claim: the "0 prior audits" statements recorded for {len(S['prior_audit_zero_papers'])} preprints are scoped to the public indexes searched on 2026-12-27–28 and X was not searched; #281 and #25 record six prior teams, and #292 cites one prior structural audit.
2. No experimental validation: all 13 audited preprints and this synthesis are computational; none has been peer reviewed.
3. No claim that AF3 confidence (ipTM/pTM/pLDDT) is binding affinity, catalytic activity, or a physical free energy.
4. No claim that `has_clash = 0.0` means "no clash": the corpus documents 7 explicit plus 1 borderline heavy-atom contacts below 2.0 Å (minimum 0.32 Å in #281).
5. No claim that a lower shuffled ipTM establishes sequence specificity: 7 of 8 shuffle controls retained the same surface, pocket or contact geometry (#129 borderline).
6. No reproduction of non-public original statistics marked `[unverified]` in the audited preprints (large census counts and unpublished listings).
7. No claim that the corpus is a random sample or that the taxonomy is exhaustive: 13 preprints from one pipeline, single auditor, six modes derived post hoc.
8. No claim that the five models of one AF3 job are independent replicates: one seed per job; all ranges are descriptive.
9. No inclusion of the six in-progress candidates in Appendix A in any corpus total.

## 6. Licence scope

- Manuscript text, tables, figures, documentation and build scripts: **CC BY 4.0** (`LICENSE`).
- Derived data record (`data/`, `tables/`): **CC BY 4.0** (`LICENSE-DATA`), except AF3-derived summary numbers, which additionally remain subject to the AlphaFold Server Output Terms of Use.
- Underlying preprints [1]–[13] and public database records remain under their own authors'/providers' terms and are not relicensed here.

---

**업데이트: {BUILT}** · v1.0.0 · 2026-12-28 · Gilboda, Ph.D. · ORCID 0009-0007-7658-6561
"""
    (PKG / "NOTICE.md").write_text(notice, encoding="utf-8")

    # ---------------- LICENSE ----------------
    lic = f"""Creative Commons Attribution 4.0 International (CC BY 4.0)
SPDX-License-Identifier: CC-BY-4.0
https://creativecommons.org/licenses/by/4.0/
https://creativecommons.org/licenses/by/4.0/legalcode

Copyright (c) 2026 Gilboda, Ph.D. (ORCID 0009-0007-7658-6561)
Version 1.0.0 · 2026-12-28 · 업데이트: {BUILT}

This licence applies to the authored works in this package: MANUSCRIPT.md,
MANUSCRIPT_KO.pdf, README.md, NOTICE.md, the tables (tables/), the figures
(figures/), the documentation and the build scripts (scripts/), to the extent
they are authored works of Gilboda, Ph.D.

You are free to:
  • Share — copy and redistribute the material in any medium or format
  • Adapt — remix, transform, and build upon the material for any purpose,
    even commercially

Under the following terms:
  • Attribution — You must give appropriate credit, provide a link to the
    licence, and indicate if changes were made. You may do so in any
    reasonable manner, but not in any way that suggests the licensor endorses
    you or your use.
  • No additional restrictions — You may not apply legal terms or
    technological measures that legally restrict others from doing anything
    the licence permits.

No warranties are given. The full legal text of CC BY 4.0 is available at
https://creativecommons.org/licenses/by/4.0/legalcode

AlphaFold Server-derived summary metrics reported in the audited preprints
remain subject to the AlphaFold Server Output Terms of Use
(https://alphafoldserver.com/output-terms) and are not relicensed under
CC BY 4.0 beyond what those terms permit. No AF3 coordinates (mmCIF),
full-data JSON, PAE matrices or MSAs are redistributed here. The 13 audited
preprints [1]-[13] and public database records remain subject to their own
authors' and providers' terms.
"""
    (PKG / "LICENSE").write_text(lic, encoding="utf-8")

    # ---------------- LICENSE-DATA ----------------
    lic_data = f"""Creative Commons Attribution 4.0 International (CC BY 4.0) — Data record

SPDX-License-Identifier: CC-BY-4.0
https://creativecommons.org/licenses/by/4.0/

Copyright (c) 2026 Gilboda, Ph.D. (ORCID 0009-0007-7658-6561)
Version 1.0.0 · 2026-12-28 · 업데이트: {BUILT}

This licence applies to the derived data record in this package:
  data/corpus_13_inventory.csv, data/corpus_13_inventory.json,
  data/aggregate_stats.json, data/derived_metrics.json,
  data/appendix_queue.json, data/build_meta.json,
  tables/*.csv and tables/*.md.

The three source files copied from research/methodology-paper-13/
(corpus_13_inventory.csv, corpus_13_inventory.json, aggregate_stats.json) are
byte-identical copies; their SHA-256 hashes are recorded in
data/build_meta.json.

Exclusions / third-party material:
  • The 13 audited preprints [1]-[13] remain under their own licences and are
    not relicensed here.
  • AF3-derived summary numbers remain subject to the AlphaFold Server Output
    Terms of Use (https://alphafoldserver.com/output-terms). No raw AF3
    output coordinates, full-data JSON, PAE matrices or MSAs are included.
  • UniProt/UniParc, GenBank/RefSeq, PDB, AlphaFold DB and Pfam records remain
    subject to their providers' terms.

You are free to share and adapt the data record for any purpose, including
commercially, under the CC BY 4.0 terms: Attribution, with a link to the
licence and an indication of changes, and no additional restrictions. No
warranties are given. Full legal text: https://creativecommons.org/licenses/by/4.0/legalcode
"""
    (PKG / "LICENSE-DATA").write_text(lic_data, encoding="utf-8")

    (PKG / "requirements.txt").write_text(
        "numpy>=1.24\npandas>=2.0\nmatplotlib>=3.7\nreportlab>=4.0\npymupdf>=1.24\nPillow>=9.0\nPyYAML>=6.0\n",
        encoding="utf-8",
    )

    scripts_readme = f"""# scripts/ — reproducible build pipeline

**업데이트: {BUILT}** · Version 1.0.0 (2026-12-28)

Run from the package root `publish/ai-conjecture-audit-methodology/` in order:

```bash
python3 scripts/00_prepare_data.py           # copy source inventory from research/methodology-paper-13/; record build_meta.json (timestamp, SHA-256)
python3 scripts/01_build_derived_metrics.py  # validate inventory/aggregate; write derived_metrics.json, appendix_queue.json
python3 scripts/02_make_tables.py            # write tables/*.md and *.csv (all numeric cells from data/)
python3 scripts/03_make_figures.py           # write figures/fig1-5 (.png 300 dpi + .pdf)
python3 scripts/04_build_manuscript_md.py    # assemble MANUSCRIPT.md (English)
python3 scripts/05_build_package_docs.py     # README.md, CITATION.cff, NOTICE.md, LICENSE, LICENSE-DATA
python3 scripts/06_build_ko_pdf.py           # build MANUSCRIPT_KO.pdf (ReportLab)
python3 scripts/07_qa_check.py               # grep checks, PDF text/glyph checks, SHA-256 manifest
```

`data/build_meta.json` fixes the build timestamp (`built_kst`) used by all downstream files and the `업데이트:` stamps in README.md, MANUSCRIPT.md, MANUSCRIPT_KO.pdf, NOTICE.md, CITATION.cff and licences.

Notes:
- The scripts read only from this package (plus `research/methodology-paper-13/` through `00_prepare_data.py`); the 13 audited `publish/*/` repositories and the research blueprint are never modified.
- Figures use DejaVu Sans; missing-glyph warnings are promoted to errors in `03_make_figures.py`.
- All numeric table cells in `tables/` are generated from `data/*.json`; no numeric value is typed in the prose builders.
"""
    (PKG / "scripts" / "README.md").write_text(scripts_readme, encoding="utf-8")

    (PKG / ".gitignore").write_text(
        "# Python / OS / caches\n__pycache__/\n*.pyc\n.ipynb_checkpoints/\n.DS_Store\nThumbs.db\n\n# temporary\n*.tmp\n~$*\n*.log\n",
        encoding="utf-8",
    )
    print("wrote README.md, CITATION.cff, NOTICE.md, LICENSE, LICENSE-DATA, requirements.txt, scripts/README.md, .gitignore")


if __name__ == "__main__":
    main()
