# NOTICE — attribution, prior-work respect, data-source terms and licence scope

**Version 1.0.0 · Release date 2026-12-28 · 업데이트: 2026-12-28 13:16 KST**

> **Status note.** This is a **computational methodology preprint package** built at `publish/ai-conjecture-audit-methodology/` (local version 1.0.0, 2026-12-28). It consolidates a complete re-verification of **13 Zenodo preprints covering 11 Claude Conjectures** (released 2026-12-26 to 2026-12-28; 13 latest Version DOIs and 13 Concept DOIs; 13/13 Publication/Preprint at the 2026-12-28 12:23 KST snapshot). **Author:** Gilboda, Ph.D. · **ORCID:** [0009-0007-7658-6561](https://orcid.org/0009-0007-7658-6561) · `@gilboda1`. No new wet-lab data, no new AlphaFold Server jobs, and not peer reviewed.

## 1. Scope

This package defines a six-step audit protocol, a six-mode failure taxonomy, and a quantitative corpus record derived from 13 previously published preprints [1]–[13] (all by the same author; see README.md §5 for their exact Version and Concept DOIs). It includes `MANUSCRIPT.md` (English), `MANUSCRIPT_KO.pdf` (Korean typeset version), `data/` (inventory, aggregate, derived metrics, Appendix A queue), `tables/`, `figures/`, and `scripts/`. The corpus snapshot is 2026-12-28 12:23 KST; the package build is 2026-12-28 13:16 KST. Any change to the 13 audited preprints after the snapshot requires regenerating the inventory.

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

1. No priority claim: the "0 prior audits" statements recorded for 8 preprints are scoped to the public indexes searched on 2026-12-27–28 and X was not searched; #281 and #25 record six prior teams, and #292 cites one prior structural audit.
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

**업데이트: 2026-12-28 13:16 KST** · v1.0.0 · 2026-12-28 · Gilboda, Ph.D. · ORCID 0009-0007-7658-6561
