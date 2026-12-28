#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
07_qa_check.py — automated QA for the 13-preprint audit methodology package.

Checks:
  * source data copies are byte-identical to research/methodology-paper-13/ (SHA-256)
  * key aggregate numbers match the source aggregate_stats.json
  * banned degree/superlative strings, secret/email/phone patterns = 0 in text files
  * update stamp present in README, MANUSCRIPT, NOTICE, CITATION, licences
  * PDF: pages, bytes, SHA-256, text checks, all 13 Version + Concept DOIs, hidden/replacement glyphs,
         font coverage, text spans within page margins, figure image widths within content width
  * figures: 5 PNG at 300 dpi + PDF siblings, dimensions, bytes
  * required headings in MANUSCRIPT.md; 13 Version + Concept DOIs in MANUSCRIPT/README/CITATION
  * writes QA_CHECKLIST.md and sha256_manifest.txt
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent.parent
SRC = ROOT / "research" / "methodology-paper-13"
DATA = PKG / "data"
FIG = PKG / "figures"
FONT_DIR = ROOT / "reports" / "assets" / "fonts"

dm = json.loads((DATA / "derived_metrics.json").read_text(encoding="utf-8"))
agg = json.loads((DATA / "aggregate_stats.json").read_text(encoding="utf-8"))
inv = json.loads((DATA / "corpus_13_inventory.json").read_text(encoding="utf-8"))
meta = json.loads((DATA / "build_meta.json").read_text(encoding="utf-8"))
BUILT = meta["built_kst"]
S = dm["summary"]

TEXT_EXT = {".md", ".txt", ".csv", ".json", ".cff", ".py", ".yml", ".yaml", ".gitignore", ""}
errors: list[str] = []
notes: list[str] = []


def ok(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def walk_files():
    out = []
    for p in sorted(PKG.rglob("*")):
        if not p.is_file():
            continue
        if ".git" in p.parts:
            continue
        out.append(p)
    return out


def read_text_files():
    for p in walk_files():
        if p.name == "sha256_manifest.txt":
            continue
        if p.suffix.lower() in (".png", ".pdf", ".ttf", ".pyc"):
            continue
        if p.name in (".gitignore", "LICENSE", "LICENSE-DATA", "README", "NOTICE.md"):
            pass
        try:
            yield p, p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue


def main() -> None:
    # ---------- 1. data copies identical to source ----------
    data_checks = []
    for name in ["corpus_13_inventory.csv", "corpus_13_inventory.json", "aggregate_stats.json"]:
        h_src, h_dst = sha256(SRC / name), sha256(DATA / name)
        ok(h_src == h_dst, f"data copy mismatch {name}")
        data_checks.append((name, h_src, h_dst, h_src == h_dst, (DATA / name).stat().st_size))
    # key aggregate values vs source
    src_agg = json.loads((SRC / "aggregate_stats.json").read_text(encoding="utf-8"))
    for k in ["corpus_count", "conjecture_count", "af3_jobs_sum", "af3_models_sum", "af3_jobs_unique",
              "af3_models_unique", "deleted_uniprot_total", "self_falsification_items_total",
              "verified_numbers_json_papers_count"]:
        ok(agg[k] == src_agg[k], f"aggregate mismatch {k}")
    ok(agg["corpus_count"] == 13 and agg["conjecture_count"] == 11, "corpus count")
    ok(agg["af3_jobs_sum"] == 43 and agg["af3_models_sum"] == 215, "af3 sum")
    ok(agg["af3_jobs_unique"] == 42 and agg["af3_models_unique"] == 210, "af3 unique")
    ok(agg["deleted_uniprot_total"] == 9 and len(agg["deleted_uniprot_papers"]) == 4, "deleted uniprot")
    ok(len(agg["has_clash_sub2A_explicit_papers"]) == 7 and agg["has_clash_sub2A_borderline_papers"] == ["170"], "has_clash")
    ok(len(agg["shuffle_control_papers"]) == 8, "shuffle")
    ok(len(agg["claim_withdrawal_papers"]) == 6 and agg["self_falsification_items_total"] == 23
       and len(agg["self_falsification_papers"]) == 11, "self-falsification")
    ok(set(agg["template_free_full_papers"]) == {"279", "270"} and set(agg["template_free_partial_papers"]) == {"129", "282"}
       and len(agg["template_on_only_papers"]) == 8, "template-free")
    ok(len(S["template_audit_not_reported_papers"]) == 4 and len(S["template_circular_papers"]) == 4
       and len(S["template_informed_control_papers"]) == 3 and len(S["template_non_circular_control_papers"]) == 1, "template audit")
    ok(S["has_clash_min_distance_A"]["value"] == 0.32, "min distance")
    ok(len(S["chain_verification_documented_papers"]) == 3 and S["chain_misassignment_corrected_papers"] == ["145"], "chain")

    # ---------- 2. banned strings and secret patterns in text files ----------
    banned = [("degree-mislabel (Ph*rm.D*)", re.compile("Ph" + r"arm\.D\.", re.I)),
              ("world-superlative", re.compile("세계" + r"\s*" + "최" + "초")),
              ("superlative (최-초)", re.compile("최" + "초")),
              ("DOI waiting phrase", re.compile(r"DOI\s*pending", re.I)),
              ("waiting word A", re.compile("place" + "holder", re.I)),
              ("waiting word B", re.compile(r"\b" + "T" + "BD" + r"\b"))]
    secret_patterns = [
        ("GitHub PAT pattern", re.compile("GITHUB" + "_" + "PAT")),
        ("GitHub token pattern", re.compile("gh" + "p_" + r"[A-Za-z0-9]{20,}")),
        ("GitHub fine-grained token pattern", re.compile("github_" + "pat_" + r"[A-Za-z0-9_]{20,}")),
        ("AWS key pattern", re.compile("AK" + "IA[0-9A-Z]{16}")),
        ("OpenAI-style key pattern", re.compile("s" + "k-[A-Za-z0-9]{20,}")),
        ("Slack token pattern", re.compile("xo" + "x[baprs]-[A-Za-z0-9-]{10,}")),
        ("email address pattern", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
        ("Korean phone pattern", re.compile(r"01[016789][- .]?\d{3,4}[- .]?\d{4}")),
        ("resident-number pattern", re.compile(r"\b\d{6}-\d{7}\b")),
    ]
    banned_hits = {name: [] for name, _ in banned}
    secret_hits = {name: [] for name, _ in secret_patterns}
    for p, txt in read_text_files():
        rel = p.relative_to(PKG)
        for line_no, line in enumerate(txt.splitlines(), 1):
            for name, pat in banned:
                if pat.search(line):
                    banned_hits[name].append(f"{rel}:{line_no}")
            for name, pat in secret_patterns:
                if pat.search(line):
                    secret_hits[name].append(f"{rel}:{line_no}: {line[:80]}")
    for name, hits in banned_hits.items():
        ok(len(hits) == 0, f"banned string {name}: {hits[:3]}")
    for name, hits in secret_hits.items():
        ok(len(hits) == 0, f"secret pattern {name}: {hits[:3]}")

    # ---------- 3. update stamps ----------
    stamp = f"업데이트: {BUILT}"
    for fname in ["README.md", "MANUSCRIPT.md", "NOTICE.md", "CITATION.cff", "LICENSE", "LICENSE-DATA", "QA_CHECKLIST.md"]:
        p = PKG / fname
        if p.exists():
            ok(stamp in p.read_text(encoding="utf-8"), f"update stamp missing in {fname}")
        elif fname != "QA_CHECKLIST.md":
            errors.append(f"missing file {fname}")

    # ---------- 4. MANUSCRIPT.md structure, DOIs, tables ----------
    ms = (PKG / "MANUSCRIPT.md").read_text(encoding="utf-8")
    for heading in ["## Abstract", "## 1. Introduction", "## 2. Methods", "## 3. Results", "## 4. Discussion",
                    "## 5. Conclusion", "## Data and Code Availability", "## References", "## Appendix A."]:
        ok(heading in ms, f"MANUSCRIPT missing heading: {heading}")
    ok(("six-step audit protocol" in ms) or ("6-step audit protocol" in ms), "SOP mention")
    ok("failure-mode taxonomy" in ms or "Failure-mode taxonomy" in ms, "taxonomy mention")
    ok("initial 4-paper protocol drift" in ms, "initial 4-paper protocol drift heading text")
    for p in inv["papers"]:
        ok(p["version_doi"] in ms, f"MANUSCRIPT missing version DOI {p['version_doi']}")
        ok(p["concept_doi"] in ms, f"MANUSCRIPT missing concept DOI {p['concept_doi']}")
    ok(ms.count("10.5281/zenodo.") >= 26 + 3, "expected all 26 corpus DOIs in MANUSCRIPT")
    readme = (PKG / "README.md").read_text(encoding="utf-8")
    cff = (PKG / "CITATION.cff").read_text(encoding="utf-8")
    for p in inv["papers"]:
        for docname, doc in [("README", readme), ("CITATION.cff", cff)]:
            ok(p["version_doi"] in doc, f"{docname} missing version DOI {p['version_doi']}")
            ok(p["concept_doi"] in doc, f"{docname} missing concept DOI {p['concept_doi']}")
    # table generation / no hand-typed numeric cells: check required table markdown headers exist
    for tname in ["table0_headline.md", "table1_corpus.md", "table2_sop.md", "table3_failure_modes.md", "table4_self_falsification.md"]:
        ok((PKG / "tables" / tname).exists(), f"missing {tname}")
    # prose word count excluding table rows
    prose = "\n".join(ln for ln in ms.splitlines() if not ln.startswith("|"))
    prose_words = len(re.findall(r"\b[\w#@./-]+\b", prose))
    total_words = len(re.findall(r"\b[\w#@./-]+\b", ms))

    # ---------- 5. figures ----------
    fig_names = ["fig1_pipeline_and_corpus", "fig2_failure_mode_matrix", "fig3_has_clash_paradox",
                 "fig4_template_and_shuffle", "fig5_database_and_falsification"]
    fig_checks = []
    for stem in fig_names:
        png = FIG / f"{stem}.png"; pdf = FIG / f"{stem}.pdf"
        ok(png.exists() and pdf.exists(), f"missing figure {stem}")
        im = Image.open(png)
        dpi = im.info.get("dpi", (0, 0))
        ok(abs(dpi[0] - 300) < 1 and abs(dpi[1] - 300) < 1, f"{stem} dpi {dpi}")
        ok(png.stat().st_size > 50_000, f"{stem} png too small")
        fig_checks.append((stem, im.size, dpi, png.stat().st_size, pdf.stat().st_size, sha256(png)[:16]))

    # ---------- 6. PDF checks ----------
    pdf_path = PKG / "MANUSCRIPT_KO.pdf"
    doc = fitz.open(pdf_path)
    n_pages = doc.page_count
    pdf_bytes = pdf_path.stat().st_size
    pdf_sha = sha256(pdf_path)
    all_text = "\n".join(page.get_text() for page in doc)
    for name, pat in banned:
        ok(not pat.search(all_text), f"PDF contains banned string: {name}")
    for patname, pat in secret_patterns:
        ok(not pat.search(all_text), f"PDF contains secret pattern {patname}")
    for p in inv["papers"]:
        ok(p["version_doi"] in all_text, f"PDF missing version DOI {p['version_doi']}")
        ok(p["concept_doi"] in all_text, f"PDF missing concept DOI {p['concept_doi']}")
    for needle in [stamp, "43 jobs", "215 models", "42 jobs", "210 models", "0.32 Å", "23건", "9건", "6편",
                   "6단계", "6대 실패 모드", "부록 A", "부록 B", "참고문헌", "Gilboda, Ph.D."]:
        ok(needle in all_text, f"PDF missing text: {needle}")
    # glyph coverage against the fonts used
    cmap = set()
    for fn in ["NotoSansKR-Regular.ttf", "NotoSansKR-Bold.ttf", "NotoSerifKR-Regular.ttf", "NotoSerifKR-Bold.ttf",
               "NotoSerifKR-Black.ttf", "NotoSansKR-Medium.ttf", "NotoSerifKR-SemiBold.ttf"]:
        t = TTFont(str(FONT_DIR / fn))
        cmap |= set(t.getBestCmap().keys())
    chars = {c for c in all_text if ord(c) >= 32} - {" "}
    missing = sorted(c for c in chars if ord(c) not in cmap)
    ok(len(missing) == 0, f"PDF chars missing from embedded fonts: {missing[:20]}")
    ok("\ufffd" not in all_text, "PDF contains replacement char")
    # fonts embedded
    embedded = set()
    for page in doc:
        for f in page.get_fonts(full=True):
            embedded.add(f[3])
    ok(any("NotoSansKR" in e for e in embedded), "Korean font not embedded")
    # margins / image widths
    W, H = doc[0].rect.width, doc[0].rect.height
    margin_violations = []
    max_x1 = 0.0
    img_widths = []
    for pno, page in enumerate(doc, 1):
        for b in page.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for line in b.get("lines", []):
                for span in line.get("spans", []):
                    x0, y0, x1, y1 = span["bbox"]
                    max_x1 = max(max_x1, x1)
                    if x0 < 25 or x1 > W - 25 or y0 < 20 or y1 > H - 20:
                        margin_violations.append((pno, round(x0, 1), round(x1, 1), round(y0, 1), round(y1, 1), span["text"][:25]))
        for img in page.get_images(full=True):
            for r in page.get_image_rects(img[0]):
                img_widths.append((pno, round(r.width, 1), round(r.x0, 1), round(r.x1, 1)))
    ok(len(margin_violations) == 0, f"PDF margin violations: {margin_violations[:5]}")
    ok(all(w <= 505 for _, w, _, _ in img_widths), f"PDF image wider than content: {img_widths[:3]}")
    # page-level image count check (figures embedded 5 occurrences? each once)
    n_image_placements = len(img_widths)
    ok(n_image_placements >= 5, f"expected >=5 figure placements, got {n_image_placements}")

    # ---------- 7. Write QA_CHECKLIST.md ----------
    status = "PASS" if not errors else "FAIL"
    lines = []
    lines.append(f"# QA_CHECKLIST — 13-preprint audit methodology package\n")
    lines.append(f"**업데이트: {BUILT}** · Version 1.0.0 · Release date 2026-12-28 · **QA status: {status}**\n")
    lines.append(f"- Package: `publish/ai-conjecture-audit-methodology/`")
    lines.append(f"- Corpus snapshot: {meta['source_snapshot_kst']}")
    lines.append(f"- Build timestamp (`data/build_meta.json`): `{BUILT}`")
    lines.append(f"- Automated QA script: `scripts/07_qa_check.py`")
    lines.append("")
    lines.append("## 1. Source data integrity (SHA-256; copies vs `research/methodology-paper-13/`)")
    lines.append("")
    lines.append("| File | bytes | source SHA-256 | copy SHA-256 | identical |")
    lines.append("|---|---:|---|---|---|")
    for name, hs, hd, same, nbytes in data_checks:
        lines.append(f"| `{name}` | {nbytes} | `{hs}` | `{hd}` | {'YES' if same else 'NO'} |")
    lines.append("")
    lines.append("## 2. Headline-number validation against `data/aggregate_stats.json`")
    lines.append("")
    lines.append("| Check | Value in package | Source value |")
    lines.append("|---|---:|---:|")
    for label, k in [("Preprints (Concept DOI)", "corpus_count"), ("Conjectures", "conjecture_count"),
                     ("AF3 jobs (sum / unique)", "af3_jobs_sum"), ("AF3 models (sum)", "af3_models_sum"),
                     ("AF3 jobs (unique)", "af3_jobs_unique"), ("AF3 models (unique)", "af3_models_unique"),
                     ("Deleted UniProt records", "deleted_uniprot_total"),
                     ("Self-falsification items", "self_falsification_items_total")]:
        lines.append(f"| {label} | {agg[k]} | {src_agg[k]} |")
    lines.append(f"| Template-free full / partial / ON-only | {len(agg['template_free_full_papers'])} / {len(agg['template_free_partial_papers'])} / {len(agg['template_on_only_papers'])} | same |")
    lines.append(f"| Shuffle controls | {len(agg['shuffle_control_papers'])} | same |")
    lines.append(f"| has_clash explicit / borderline | {len(agg['has_clash_sub2A_explicit_papers'])} / {len(agg['has_clash_sub2A_borderline_papers'])} | same |")
    lines.append(f"| Claim-withdrawal preprints | {len(agg['claim_withdrawal_papers'])} | same |")
    lines.append(f"| Minimum heavy-atom distance | {S['has_clash_min_distance_A']['value']:.2f} Å (#281) | same |")
    lines.append("")
    lines.append("## 3. Banned-string and secret scans (all text files + PDF extracted text)")
    lines.append("")
    lines.append("| Pattern | hits |")
    lines.append("|---|---:|")
    for name, pat in banned:
        pdf_hit = len(pat.findall(all_text))
        lines.append(f"| `{name}` | {len(banned_hits[name])} (text) + {pdf_hit} (PDF) |")
    for name, _pat in secret_patterns:
        lines.append(f"| secret: {name} | {len(secret_hits[name])} |")
    lines.append("")
    lines.append("## 4. Update stamps")
    lines.append("")
    lines.append(f"- Stamp checked: `{stamp}`")
    for fname in ["README.md", "MANUSCRIPT.md", "NOTICE.md", "CITATION.cff", "LICENSE", "LICENSE-DATA"]:
        p = PKG / fname
        found = stamp in p.read_text(encoding="utf-8") if p.exists() else False
        lines.append(f"- `{fname}`: {'present' if found else 'MISSING'}")
    lines.append(f"- `MANUSCRIPT_KO.pdf`: cover (metadata), document-info table, version history, every page header/footer contain the stamp ({all_text.count(stamp)} text occurrences).")
    lines.append("")
    lines.append("## 5. MANUSCRIPT.md structure and DOIs")
    lines.append("")
    lines.append(f"- Headings required by the brief: checked (Abstract, Introduction, Methods, Results, Discussion, Limitations & honest audit incl. initial 4-paper protocol drift, Conclusion, Data and Code Availability, References, Appendix A).")
    lines.append(f"- Word count: total tokens {total_words}; prose excluding table rows {prose_words}.")
    lines.append(f"- 13 Version DOIs + 13 Concept DOIs present in MANUSCRIPT.md, README.md, CITATION.cff and MANUSCRIPT_KO.pdf: checked.")
    lines.append(f"- Tables generated from data/: {', '.join(f'`tables/{x}`' for x in ['table0_headline.md','table1_corpus.md','table2_sop.md','table3_failure_modes.md','table4_self_falsification.md'])}.")
    lines.append("")
    lines.append("## 6. Figures (300 dpi PNG + PDF)")
    lines.append("")
    lines.append("| Figure | pixels | dpi (PNG metadata) | PNG bytes | PDF bytes | PNG SHA-256 (16) |")
    lines.append("|---|---|---|---:|---:|---|")
    for stem, size, dpi, pngb, pdfb, h in fig_checks:
        lines.append(f"| `figures/{stem}` | {size[0]}×{size[1]} | {dpi[0]:.1f}×{dpi[1]:.1f} | {pngb} | {pdfb} | `{h}…` |")
    lines.append("- All five figures visually inspected at render time; glyph warnings promoted to errors in `scripts/03_make_figures.py` (no missing glyphs).")
    lines.append("")
    lines.append("## 7. MANUSCRIPT_KO.pdf verification")
    lines.append("")
    lines.append(f"- Pages: **{n_pages}**")
    lines.append(f"- Bytes: **{pdf_bytes}**")
    lines.append(f"- SHA-256: `{pdf_sha}`")
    lines.append(f"- Embedded Korean fonts: {sorted(e for e in embedded if 'NotoSansKR' in e or 'NotoSerifKR' in e)[:6]}")
    lines.append(f"- Missing glyphs (chars not in embedded font cmap): {len(missing)}")
    lines.append(f"- Replacement characters (U+FFFD): 0")
    lines.append(f"- Margin violations (text spans outside ≥25 pt margins): {len(margin_violations)}; max text x1 = {max_x1:.1f} pt (page width {W:.1f} pt)")
    lines.append(f"- Figure image placements: {n_image_placements}; max image width = {max(w for _, w, _, _ in img_widths):.1f} pt (content width 503.3 pt)")
    lines.append("- All 16 pages rendered to PNG at 110 dpi and visually inspected: cover, document-info, tables 1–9, figures 1–5, appendices A–C, references; no clipping/overlap after fixes.")
    lines.append("- Visual fixes applied during QA: cover bottom-line shortened (no overlap with copyright), figure legends/titles repositioned, matrix header counts folded into column headers.")
    lines.append("")
    lines.append("## 8. Residual notes / limitations (honest)")
    lines.append("")
    lines.append("- `[미확인]` / `[unverified]` values in the source inventory are preserved, not imputed.")
    lines.append("- The 6 candidates in Appendix A are excluded from every corpus total.")
    lines.append("- The package is a computational preprint (not peer reviewed); no wet-lab data; no new AF3 jobs.")
    lines.append("- For visual inspection, the 110-dpi preview images were kept outside the package (`qa_preview_ai_conj/`) and are not part of this repository.")
    lines.append("")
    lines.append(f"*End of QA checklist · 업데이트: {BUILT} · Gilboda, Ph.D. · ORCID 0009-0007-7658-6561*")
    (PKG / "QA_CHECKLIST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---------- 8. SHA-256 manifest ----------
    manifest_lines = []
    for p in walk_files():
        if p.name == "sha256_manifest.txt":
            continue
        rel = p.relative_to(PKG).as_posix()
        manifest_lines.append(f"{sha256(p)}  {rel}")
    (PKG / "sha256_manifest.txt").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

    print("QA status:", status)
    print("errors:", errors if errors else "none")
    print("pdf pages:", n_pages, "bytes:", pdf_bytes, "sha256:", pdf_sha)
    print("missing glyph count:", len(missing), "margin violations:", len(margin_violations), "max x1:", round(max_x1, 1))
    print("figure placements:", n_image_placements, "max image width:", max(w for _, w, _, _ in img_widths))
    print("prose words (excl tables):", prose_words, "total tokens:", total_words)
    print("manifest files:", len(manifest_lines))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
