# QA_CHECKLIST — 13-preprint audit methodology package

**업데이트: 2026-12-28 13:16 KST** · Version 1.0.0 · Release date 2026-12-28 · **QA status: PASS**

- Package: `publish/ai-conjecture-audit-methodology/`
- Corpus snapshot: 2026-12-28 12:23 KST
- Build timestamp (`data/build_meta.json`): `2026-12-28 13:16 KST`
- Automated QA script: `scripts/07_qa_check.py`

## 1. Source data integrity (SHA-256; copies vs `research/methodology-paper-13/`)

| File | bytes | source SHA-256 | copy SHA-256 | identical |
|---|---:|---|---|---|
| `corpus_13_inventory.csv` | 25530 | `648fda0d2eab9df133463c5cac4ee343ab50dfb771005bbb1bf653fcc4183290` | `648fda0d2eab9df133463c5cac4ee343ab50dfb771005bbb1bf653fcc4183290` | YES |
| `corpus_13_inventory.json` | 42077 | `9ad9589440e1321636c97f0b16199995f049456426654373b4c0868e202ba8aa` | `9ad9589440e1321636c97f0b16199995f049456426654373b4c0868e202ba8aa` | YES |
| `aggregate_stats.json` | 3479 | `d1524ea0f29b6a3c91448ef16a520f620ed896fcd1e7d4822017db150db3b438` | `d1524ea0f29b6a3c91448ef16a520f620ed896fcd1e7d4822017db150db3b438` | YES |

## 2. Headline-number validation against `data/aggregate_stats.json`

| Check | Value in package | Source value |
|---|---:|---:|
| Preprints (Concept DOI) | 13 | 13 |
| Conjectures | 11 | 11 |
| AF3 jobs (sum / unique) | 43 | 43 |
| AF3 models (sum) | 215 | 215 |
| AF3 jobs (unique) | 42 | 42 |
| AF3 models (unique) | 210 | 210 |
| Deleted UniProt records | 9 | 9 |
| Self-falsification items | 23 | 23 |
| Template-free full / partial / ON-only | 2 / 2 / 8 | same |
| Shuffle controls | 8 | same |
| has_clash explicit / borderline | 7 / 1 | same |
| Claim-withdrawal preprints | 6 | same |
| Minimum heavy-atom distance | 0.32 Å (#281) | same |

## 3. Banned-string and secret scans (all text files + PDF extracted text)

| Pattern | hits |
|---|---:|
| `degree-mislabel (Ph*rm.D*)` | 0 (text) + 0 (PDF) |
| `world-superlative` | 0 (text) + 0 (PDF) |
| `superlative (최-초)` | 0 (text) + 0 (PDF) |
| `DOI waiting phrase` | 0 (text) + 0 (PDF) |
| `waiting word A` | 0 (text) + 0 (PDF) |
| `waiting word B` | 0 (text) + 0 (PDF) |
| secret: GitHub PAT pattern | 0 |
| secret: GitHub token pattern | 0 |
| secret: GitHub fine-grained token pattern | 0 |
| secret: AWS key pattern | 0 |
| secret: OpenAI-style key pattern | 0 |
| secret: Slack token pattern | 0 |
| secret: email address pattern | 0 |
| secret: Korean phone pattern | 0 |
| secret: resident-number pattern | 0 |

## 4. Update stamps

- Stamp checked: `업데이트: 2026-12-28 13:16 KST`
- `README.md`: present
- `MANUSCRIPT.md`: present
- `NOTICE.md`: present
- `CITATION.cff`: present
- `LICENSE`: present
- `LICENSE-DATA`: present
- `MANUSCRIPT_KO.pdf`: cover (metadata), document-info table, version history, every page header/footer contain the stamp (19 text occurrences).

## 5. MANUSCRIPT.md structure and DOIs

- Headings required by the brief: checked (Abstract, Introduction, Methods, Results, Discussion, Limitations & honest audit incl. initial 4-paper protocol drift, Conclusion, Data and Code Availability, References, Appendix A).
- Word count: total tokens 8177; prose excluding table rows 6246.
- 13 Version DOIs + 13 Concept DOIs present in MANUSCRIPT.md, README.md, CITATION.cff and MANUSCRIPT_KO.pdf: checked.
- Tables generated from data/: `tables/table0_headline.md`, `tables/table1_corpus.md`, `tables/table2_sop.md`, `tables/table3_failure_modes.md`, `tables/table4_self_falsification.md`.

## 6. Figures (300 dpi PNG + PDF)

| Figure | pixels | dpi (PNG metadata) | PNG bytes | PDF bytes | PNG SHA-256 (16) |
|---|---|---|---:|---:|---|
| `figures/fig1_pipeline_and_corpus` | 4020×2718 | 300.0×300.0 | 543527 | 57276 | `7ffafc39ec8f23ae…` |
| `figures/fig2_failure_mode_matrix` | 4029×2716 | 300.0×300.0 | 396978 | 43887 | `54941229da779cb6…` |
| `figures/fig3_has_clash_paradox` | 3959×2291 | 300.0×300.0 | 372707 | 42012 | `207d7283b3a148af…` |
| `figures/fig4_template_and_shuffle` | 4517×2353 | 300.0×300.0 | 392341 | 41113 | `298351eade765024…` |
| `figures/fig5_database_and_falsification` | 4034×2120 | 300.0×300.0 | 284327 | 41873 | `df361f7b21acdf51…` |
- All five figures visually inspected at render time; glyph warnings promoted to errors in `scripts/03_make_figures.py` (no missing glyphs).

## 7. MANUSCRIPT_KO.pdf verification

- Pages: **16**
- Bytes: **2376082**
- SHA-256: `fcc33784439596442b102bff2fbf38d1488fcc7be519201064ec6bd5dba76892`
- Embedded Korean fonts: ['AAAAAA+NotoSansKR-Bold', 'AAAAAA+NotoSansKR-Medium', 'AAAAAA+NotoSansKR-Regular', 'AAAAAA+NotoSerifKR-Black', 'AAAAAA+NotoSerifKR-Bold', 'AAAAAA+NotoSerifKR-Regular']
- Missing glyphs (chars not in embedded font cmap): 0
- Replacement characters (U+FFFD): 0
- Margin violations (text spans outside ≥25 pt margins): 0; max text x1 = 550.5 pt (page width 595.3 pt)
- Figure image placements: 5; max image width = 503.3 pt (content width 503.3 pt)
- All 16 pages rendered to PNG at 110 dpi and visually inspected: cover, document-info, tables 1–9, figures 1–5, appendices A–C, references; no clipping/overlap after fixes.
- Visual fixes applied during QA: cover bottom-line shortened (no overlap with copyright), figure legends/titles repositioned, matrix header counts folded into column headers.

## 8. Residual notes / limitations (honest)

- `[미확인]` / `[unverified]` values in the source inventory are preserved, not imputed.
- The 6 candidates in Appendix A are excluded from every corpus total.
- The package is a computational preprint (not peer reviewed); no wet-lab data; no new AF3 jobs.
- For visual inspection, the 110-dpi preview images were kept outside the package (`qa_preview_ai_conj/`) and are not part of this repository.

*End of QA checklist · 업데이트: 2026-12-28 13:16 KST · Gilboda, Ph.D. · ORCID 0009-0007-7658-6561*
