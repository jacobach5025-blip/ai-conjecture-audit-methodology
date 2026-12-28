# scripts/ — reproducible build pipeline

**업데이트: 2026-12-28 13:16 KST** · Version 1.0.0 (2026-12-28)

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
