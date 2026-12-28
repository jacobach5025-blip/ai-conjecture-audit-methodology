#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
06_build_ko_pdf.py — build MANUSCRIPT_KO.pdf (Korean typeset preprint) with ReportLab.

Reads data/derived_metrics.json, data/corpus_13_inventory.json, data/aggregate_stats.json,
      data/appendix_queue.json, data/build_meta.json and figures/fig1-5 (*.png, 300 dpi).
Writes MANUSCRIPT_KO.pdf.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY, TA_RIGHT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak,
                                CondPageBreak, Table, TableStyle, Image, KeepTogether, Flowable,
                                NextPageTemplate)

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent.parent
DATA = PKG / "data"
FIG = PKG / "figures"
FONT_DIR = ROOT / "reports" / "assets" / "fonts"
OUT_PDF = PKG / "MANUSCRIPT_KO.pdf"

dm = json.loads((DATA / "derived_metrics.json").read_text(encoding="utf-8"))
inv = json.loads((DATA / "corpus_13_inventory.json").read_text(encoding="utf-8"))
appendix = json.loads((DATA / "appendix_queue.json").read_text(encoding="utf-8"))["candidates"]
meta = json.loads((DATA / "build_meta.json").read_text(encoding="utf-8"))
S = dm["summary"]
BUILT = meta["built_kst"]
SNAP = meta["source_snapshot_kst"]
VERSION = "v1.0.0"
DATADATE = "2026-12-28"

for name, fn in [
    ("NotoSansKR", "NotoSansKR-Regular.ttf"),
    ("NotoSansKR-Medium", "NotoSansKR-Medium.ttf"),
    ("NotoSansKR-Bold", "NotoSansKR-Bold.ttf"),
    ("NotoSerifKR-Regular", "NotoSerifKR-Regular.ttf"),
    ("NotoSerifKR-SemiBold", "NotoSerifKR-SemiBold.ttf"),
    ("NotoSerifKR-Bold", "NotoSerifKR-Bold.ttf"),
    ("NotoSerifKR-Black", "NotoSerifKR-Black.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONT_DIR, fn)))
addMapping("NotoSansKR", 0, 0, "NotoSansKR")
addMapping("NotoSansKR", 1, 0, "NotoSansKR-Bold")
addMapping("NotoSansKR", 0, 1, "NotoSansKR")
addMapping("NotoSansKR", 1, 1, "NotoSansKR-Bold")
addMapping("NotoSerifKR", 0, 0, "NotoSerifKR-Regular")
addMapping("NotoSerifKR", 1, 0, "NotoSerifKR-Bold")

NAVY = HexColor("#1B2A41")
NAVY_SOFT = HexColor("#2C4360")
SLATE = HexColor("#54657A")
INK = HexColor("#1F2937")
MUTED = HexColor("#6B7A8C")
LIGHT = HexColor("#8A97A8")
RULE = HexColor("#CBD3DD")
RULE_LIGHT = HexColor("#E1E6EC")
PANEL = HexColor("#F4F7FA")
PANEL_WARM = HexColor("#FAF8F3")
GOLD = HexColor("#C8A45C")
GOLD_DARK = HexColor("#8A6A2C")
GREEN = HexColor("#2B6654")
RED_DARK = HexColor("#8E4139")
TERRA = HexColor("#B05A3C")
TERRA_DARK = HexColor("#8D452C")
TEAL = HexColor("#1F6F8B")

W, H = A4
LM = 46
RM = 46
CONTENT_W = W - LM - RM


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


_TAG_RE = r"(?:/?)(?:b|br|code|font|i|sub|sup)"


def clean(s):
    """Escape bare & and < while preserving the small set of Paragraph markup tags we use."""
    s = str(s)
    s = re.sub(r"&(?!(?:amp|lt|gt|#\d+|#x[0-9a-fA-F]+);)", "&amp;", s)
    s = re.sub(rf"<(?!/?{_TAG_RE}\b)", "&lt;", s)
    return s


S_ = {}
S_["body"] = ParagraphStyle("body", fontName="NotoSansKR", fontSize=8.25, leading=12.9,
                            textColor=INK, alignment=TA_JUSTIFY, wordWrap="CJK", spaceAfter=3.4)
S_["abstract"] = ParagraphStyle("abstract", fontName="NotoSansKR", fontSize=8.05, leading=12.5,
                                textColor=INK, alignment=TA_JUSTIFY, wordWrap="CJK", spaceAfter=3.4)
S_["kw"] = ParagraphStyle("kw", fontName="NotoSansKR", fontSize=7.45, leading=11.0,
                          textColor=NAVY_SOFT, alignment=TA_LEFT, wordWrap="CJK")
S_["ref"] = ParagraphStyle("ref", fontName="NotoSansKR", fontSize=6.1, leading=8.3,
                           textColor=INK, alignment=TA_LEFT, wordWrap="CJK", leftIndent=15,
                           firstLineIndent=-15, spaceAfter=1.3)
S_["small"] = ParagraphStyle("small", fontName="NotoSansKR", fontSize=7.1, leading=10.5,
                             textColor=SLATE, wordWrap="CJK", alignment=TA_LEFT, spaceAfter=3)
S_["caption"] = ParagraphStyle("caption", fontName="NotoSansKR", fontSize=7.15, leading=9.9,
                               textColor=INK, wordWrap="CJK", alignment=TA_LEFT, spaceAfter=4)
S_["note"] = ParagraphStyle("note", fontName="NotoSansKR", fontSize=6.35, leading=8.8,
                            textColor=MUTED, wordWrap="CJK", alignment=TA_LEFT, spaceAfter=6, spaceBefore=2.5)
S_["figcap"] = ParagraphStyle("figcap", fontName="NotoSansKR", fontSize=7.05, leading=9.9,
                              textColor=INK, wordWrap="CJK", alignment=TA_LEFT, spaceBefore=2.5, spaceAfter=5)
S_["h1"] = ParagraphStyle("H1", fontName="NotoSerifKR-Bold", fontSize=15.6, leading=20.6,
                          textColor=NAVY, wordWrap="CJK", spaceBefore=0, spaceAfter=2, alignment=TA_LEFT)
S_["h2"] = ParagraphStyle("H2", fontName="NotoSerifKR-Bold", fontSize=11.2, leading=15.4,
                          textColor=NAVY, wordWrap="CJK", spaceBefore=5.5, spaceAfter=2.1, alignment=TA_LEFT,
                          keepWithNext=1)
S_["h3"] = ParagraphStyle("h3", fontName="NotoSansKR-Bold", fontSize=9.2, leading=12.5,
                          textColor=NAVY_SOFT, wordWrap="CJK", spaceBefore=4.0, spaceAfter=1.6, alignment=TA_LEFT,
                          keepWithNext=1)
S_["cell"] = ParagraphStyle("cell", fontName="NotoSansKR", fontSize=6.75, leading=9.3,
                            textColor=INK, wordWrap="CJK", alignment=TA_LEFT)
S_["cellc"] = ParagraphStyle("cellc", parent=S_["cell"], alignment=TA_CENTER)
S_["cellr"] = ParagraphStyle("cellr", parent=S_["cell"], alignment=TA_RIGHT)
S_["cellh"] = ParagraphStyle("cellh", fontName="NotoSansKR-Bold", fontSize=6.75, leading=9.3,
                             textColor=white, wordWrap="CJK", alignment=TA_LEFT)
S_["cellhc"] = ParagraphStyle("cellhc", parent=S_["cellh"], alignment=TA_CENTER)
S_["cellf"] = ParagraphStyle("cellf", fontName="NotoSansKR-Bold", fontSize=6.75, leading=9.3,
                             textColor=NAVY, wordWrap="CJK", alignment=TA_LEFT)
S_["callout_t"] = ParagraphStyle("callout_t", fontName="NotoSansKR-Bold", fontSize=7.9, leading=10.8,
                                 textColor=NAVY, alignment=TA_LEFT, spaceAfter=1.5)
S_["callout_b"] = ParagraphStyle("callout_b", fontName="NotoSansKR", fontSize=7.35, leading=11.1,
                                 textColor=INK, alignment=TA_JUSTIFY, wordWrap="CJK")


class Rule(Flowable):
    def __init__(self, width, thickness=1.0, color=GOLD, space_before=4, space_after=6, align="left"):
        Flowable.__init__(self)
        self.width = width
        self.thickness = thickness
        self.color = color
        self.sb = space_before
        self.sa = space_after
        self.align = align
        self.height = thickness + space_before + space_after

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(self.color)
        y = self.sa
        if self.align == "center":
            x = (CONTENT_W - self.width) / 2.0
        else:
            x = 0
        c.rect(x, y, self.width, self.thickness, fill=1, stroke=0)
        c.restoreState()


def P(text, style="body"):
    return Paragraph(clean(text), S_[style])


def h1(num, title, need=260):
    return [CondPageBreak(need),
            Paragraph(f'<font name="NotoSansKR-Bold" size="8" color="#C8A45C">{num}</font>',
                      ParagraphStyle("h1num", fontName="NotoSansKR-Bold", fontSize=8.5, leading=11,
                                     textColor=GOLD, spaceAfter=1)),
            Paragraph(title, S_["h1"]),
            Rule(64, 2.2, NAVY, 2, 10, "left")]


def h2(text):
    return [CondPageBreak(200), Paragraph(f'<font color="#C8A45C">▍</font> {text}', S_["h2"])]


def h3(text):
    return Paragraph(text, S_["h3"])


def cell(txt, style="cell", size=None, leading=None, align=None):
    st = S_[style]
    if size is not None or leading is not None or align is not None:
        kw = {"parent": st}
        if size is not None:
            kw["fontSize"] = size
        if leading is not None:
            kw["leading"] = leading
        if align is not None:
            kw["alignment"] = align
        st = ParagraphStyle(st.name + "_v", **kw)
    return Paragraph(str(txt), st)


def make_table(data, widths, header=True, first_bold=True, font_size=6.9, leading=9.5,
               aligns=None, zebra=True, header_bg=NAVY, top_pad=1.7, bottom_pad=1.7, pad_lr=3.2,
               repeat_rows=None):
    rows = []
    for i, row in enumerate(data):
        rr = []
        for j, val in enumerate(row):
            if isinstance(val, Paragraph):
                rr.append(val)
                continue
            if header and i == 0:
                st = S_["cellh"]
            elif j == 0 and first_bold:
                st = S_["cellf"]
            else:
                st = S_["cell"]
            st = ParagraphStyle(st.name + "_x", parent=st, fontSize=font_size, leading=leading)
            rr.append(Paragraph(clean(val), st))
        rows.append(rr)
    t = Table(rows, colWidths=widths, repeatRows=(1 if header else 0) if repeat_rows is None else repeat_rows,
              hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), pad_lr),
        ("RIGHTPADDING", (0, 0), (-1, -1), pad_lr),
        ("TOPPADDING", (0, 0), (-1, -1), top_pad),
        ("BOTTOMPADDING", (0, 0), (-1, -1), bottom_pad),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, HexColor("#DCE2E9")),
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, NAVY),
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
    ]
    if zebra and len(rows) > 2:
        for r in range(1, len(rows)):
            if r % 2 == 0:
                cmds.append(("BACKGROUND", (0, r), (-1, r), HexColor("#F5F7FA")))
    if header:
        cmds.append(("LINEBELOW", (0, 0), (-1, 0), 0.9, NAVY))
    t.setStyle(TableStyle(cmds))
    return t


def table_block(num, title, table, note=None):
    prefix = f"<b>표 {num}.</b>  " if num else ""
    items = [Spacer(1, 2),
             Paragraph(clean(f'<font color="#1B2A41">{prefix}</font>{title}'), S_["caption"]),
             table]
    items.append(Paragraph(clean(note), S_["note"]) if note else Spacer(1, 8))
    return KeepTogether(items)


def table_split(num, title, table, note=None):
    prefix = f"<b>표 {num}.</b>  " if num else ""
    items = [Spacer(1, 2),
             Paragraph(clean(f'<font color="#1B2A41">{prefix}</font>{title}'), S_["caption"]),
             table]
    items.append(Paragraph(clean(note), S_["note"]) if note else Spacer(1, 6))
    return items


def figure_block(num, fname, caption, width=None):
    width = width or CONTENT_W
    path = os.path.join(FIG, fname)
    img = Image(path)
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth = width
    img.drawHeight = width * ratio
    img.hAlign = "CENTER"
    return KeepTogether([
        Spacer(1, 4), img,
        Paragraph(clean(f'<font color="#1B2A41"><b>그림 {num}.</b></font>  {caption} · 파일: <code>figures/{fname}</code>'), S_["figcap"]),
    ])


def callout(title, text, accent=GOLD, bg=PANEL):
    inner = [[Paragraph(clean(esc(title)), S_["callout_t"])], [Paragraph(clean(text), S_["callout_b"])]]
    t = Table(inner, colWidths=[CONTENT_W - 14], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, accent),
        ("LEFTPADDING", (0, 0), (-1, -1), 11),
        ("RIGHTPADDING", (0, 0), (-1, -1), 11),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 1),
        ("TOPPADDING", (0, 1), (-1, 1), 1),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
    ]))
    return KeepTogether([Spacer(1, 2), t, Spacer(1, 7)])


TITLE_KO = ("AI 생성 생물학 가설의 독립 계산 감사 — 13편 프리프린트에서 도출한 6단계 감사 프로토콜, "
            "실패 모드 택소노미, 자기반증 원장")
SUBTITLE_KO = "Independent Computational Auditing of AI-Generated Biological Conjectures: A 13-Preprint Protocol, Failure-Mode Taxonomy, and Corpus"


def draw_cover(c, doc):
    c.saveState()
    c.setFillColor(HexColor("#FBFAF7"))
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(NAVY)
    c.rect(0, H - 10, W, 12, fill=1, stroke=0)
    c.rect(0, 0, 7, H, fill=1, stroke=0)

    c.setFillColor(NAVY)
    c.setFont("NotoSansKR-Bold", 9)
    c.drawString(LM + 4, H - 68, "RESEARCH PAPER · PREPRINT", charSpace=2.2)
    c.setFillColor(SLATE)
    c.setFont("NotoSansKR", 7.6)
    c.drawRightString(W - LM, H - 68, f"데이터 스냅샷 {SNAP}  |  버전 {VERSION} · 2026-12-28")
    c.setStrokeColor(RULE)
    c.setLineWidth(0.7)
    c.line(LM + 4, H - 82, W - LM, H - 82)

    c.setFillColor(NAVY)
    c.roundRect(LM + 4, H - 122, 500, 21, 2, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("NotoSansKR-Bold", 6.5)
    c.drawCentredString(LM + 4 + 250, H - 115.5,
                        "13 PREPRINTS · 11 CONJECTURES · 43 AF3 JOBS / 215 MODELS (UNIQUE 42 / 210) · 6-STEP SOP · 6 FAILURE MODES")

    c.setFillColor(NAVY)
    c.setFont("NotoSerifKR-Black", 29.0)
    c.drawString(LM + 2, H - 184, "AI 생성 생물학 가설의")
    c.drawString(LM + 2, H - 228, "독립 계산 감사")
    c.setFont("NotoSerifKR-Bold", 15.0)
    c.setFillColor(NAVY_SOFT)
    c.drawString(LM + 2, H - 264, "13편 프리프린트 · 6단계 SOP · 6대 실패 모드 · 자기반증 원장")
    c.setFillColor(SLATE)
    c.setFont("NotoSansKR-Medium", 7.0)
    c.drawString(LM + 4, H - 287, SUBTITLE_KO)
    c.setFillColor(GOLD)
    c.rect(LM + 4, H - 304, 54, 2.4, fill=1, stroke=0)

    c.setFillColor(NAVY)
    c.setFont("NotoSansKR-Bold", 8.0)
    c.drawString(LM + 4, H - 326, "핵심 수치 — 13편 / 11 Conjecture 검증 원장", charSpace=0.5)

    px, py, pw, ph = LM + 4, H - 452, W - 2 * LM - 8, 114
    c.setFillColor(white)
    c.setStrokeColor(RULE_LIGHT)
    c.setLineWidth(0.7)
    c.roundRect(px, py, pw, ph, 3, fill=1, stroke=1)
    stats = [
        ("코퍼스 · Conjecture", f"{S['corpus_count']}편 / {S['conjecture_count']}개", "Concept DOI 13 · Version DOI 13\n13/13 Publication / Preprint", GREEN),
        ("AF3 규모", f"{S['af3_jobs_sum']} jobs · {S['af3_models_sum']} models", f"고유 {S['af3_jobs_unique']} jobs · {S['af3_models_unique']} models\n292-P3 WT 5 = 292-P1 J1 재사용", TEAL),
        ("템플릿 · 셔플", f"FREE 2+2 · ON 8", "순환 4 · 비순환 대조 1\n템플릿정보 3 · 미보고 4 · 셔플 8편", GOLD_DARK),
        ("DB · 물리 · 자기반증", f"9삭제 · 7+1 · 6편", "has_clash 모순 명시 7 + 경계 1\n자기반증 23건/11편 · 가설 철회 6편", TERRA),
    ]
    colw = pw / 4.0
    for i, (nm, val, sub, col) in enumerate(stats):
        cx = px + colw * i
        if i > 0:
            c.setStrokeColor(RULE_LIGHT)
            c.line(cx, py + 12, cx, py + ph - 12)
        c.setFillColor(col)
        c.setFont("NotoSansKR-Bold", 6.2)
        c.drawString(cx + 7, py + ph - 19, nm)
        c.setFillColor(NAVY)
        c.setFont("NotoSerifKR-Bold", 11.6 if len(val) <= 17 else 9.4)
        c.drawString(cx + 6, py + ph - 46, val)
        c.setFillColor(MUTED)
        c.setFont("NotoSansKR", 4.9)
        for k, line in enumerate(sub.split("\n")):
            c.drawString(cx + 7, py + ph - 64 - k * 9, line)
        c.setFillColor(col)
        c.rect(cx + 7, py + 13, 28, 1.8, fill=1, stroke=0)

    c.setFillColor(GOLD)
    c.rect(LM + 4, H - 530, 2.2, 50, fill=1, stroke=0)
    c.setFillColor(HexColor("#33465C"))
    c.setFont("NotoSerifKR-Regular", 7.4)
    c.drawString(LM + 18, H - 490,
                 "“재현 가능한 감사는 모든 보고 수치가 공개 기록, 버전이 붙은 출력 파일, 그리고")
    c.drawString(LM + 18, H - 503,
                 "명시된 결정 규칙으로 추적되는 감사다 — 그리고 철회한 주장까지 원장에 남긴다.”")
    c.setFillColor(SLATE)
    c.setFont("NotoSansKR", 6.2)
    c.drawString(LM + 18, H - 521, "본 논문 Ⅱ장 방법 핵심 문장 (영문 원고 §2)")

    c.setFillColor(NAVY)
    c.setFont("NotoSansKR-Bold", 8.0)
    c.drawString(LM + 4, H - 550, "실패 모드 한눈에 (F1–F6 · 13편 매핑)", charSpace=0.5)
    vx, vy, vw, vh = LM + 4, H - 636, W - 2 * LM - 8, 72
    c.setFillColor(PANEL)
    c.setStrokeColor(RULE_LIGHT)
    c.roundRect(vx, vy, vw, vh, 2, fill=1, stroke=1)
    verdicts = [
        ("F1 ID·재현 격차", f"삭제 9건 / 4편", "재현 격차 다수·대규모 통계\n[미확인] 분리", TERRA),
        ("F2 템플릿 순환", f"순환 4 · 대조 1", "template-informed 3\n감사 미보고 4", GOLD_DARK),
        ("F3 체인 오배정", f"정정 1 · 검증 3", "#145 B=ATP 정정\nmmCIF assert 3편", TEAL),
        ("F4 셔플 착시", f"7/8 유지 + 경계 1", "표면·포켓·접촉 유지\n특이성 주장 철회", TEAL),
        ("F5 has_clash 모순", f"명시 7 + 경계 1", "최소 0.32 Å (#281)\n<2.0 Å 기준선", RED_DARK),
        ("F6 자기반증", f"철회 6편", "원장 23건 / 11편\n음성 결과 공개", NAVY),
    ]
    vw6 = vw / 6.0
    for i, (h, deg, verdict, col) in enumerate(verdicts):
        cx = vx + vw6 * i
        if i > 0:
            c.setStrokeColor(RULE_LIGHT)
            c.line(cx, vy + 8, cx, vy + vh - 8)
        c.setFillColor(col)
        c.setFont("NotoSansKR-Bold", 6.5)
        c.drawString(cx + 6, vy + vh - 14, h)
        c.setFillColor(NAVY)
        c.setFont("NotoSansKR-Bold", 6.6)
        c.drawString(cx + 6, vy + vh - 28, deg)
        c.setFillColor(col)
        c.setFont("NotoSansKR", 5.0)
        for k, line in enumerate(verdict.split("\n")):
            c.drawString(cx + 6, vy + 26 - k * 7.4, line)

    c.setStrokeColor(RULE)
    c.setLineWidth(0.7)
    c.line(LM + 4, 165, W - LM, 165)
    meta_rows = [
        ("데이터 스냅샷", SNAP, LM + 4),
        ("발행일", "2026-12-28", LM + 132),
        ("업데이트", BUILT, LM + 208),
        ("버전", VERSION, LM + 360),
        ("작성", "Gilboda, Ph.D.", LM + 412),
    ]
    for lab, val, x in meta_rows:
        c.setFillColor(MUTED)
        c.setFont("NotoSansKR-Bold", 6.0)
        c.drawString(x, 146, lab)
        c.setFillColor(GOLD_DARK if lab == "업데이트" else NAVY)
        c.setFont("NotoSansKR-Bold" if lab == "업데이트" else "NotoSansKR-Medium", 6.6)
        c.drawString(x, 130, val)
    c.setFillColor(MUTED)
    c.setFont("NotoSansKR-Bold", 6.4)
    c.drawString(LM + 4, 102, "문서 성격 · 자원 유형")
    c.setFillColor(NAVY)
    c.setFont("NotoSansKR-Medium", 7.0)
    c.drawString(LM + 4, 86, "로컬 프리프린트 패키지 v1.0.0 (Preprint) — 컴퓨테이션 · 동료심사 전 · 습식 실험 없음 · 신규 AF3 작업 없음 · 작성: Gilboda, Ph.D.")
    c.setFillColor(GOLD_DARK)
    c.setFont("NotoSansKR-Bold", 5.8)
    c.drawString(LM + 4, 69,
                 f"업데이트: {BUILT}  ·  버전 {VERSION}  ·  ORCID 0009-0007-7658-6561  ·  라이선스 CC BY 4.0  ·  스냅샷 {SNAP}")
    c.setStrokeColor(RULE_LIGHT)
    c.line(LM + 4, 54, W - LM, 54)
    c.setFillColor(LIGHT)
    c.setFont("NotoSansKR", 5.8)
    c.drawString(LM + 4, 38,
                 "모든 수치는 data/*.json·aggregate_stats.json에서 코드 생성 · AF3 파생 수치는 AlphaFold Server Output Terms 적용")
    c.drawRightString(W - LM, 38, "2026 © Gilboda")
    c.restoreState()


def _header_footer(c, doc):
    if doc.page == 1:
        return
    c.saveState()
    c.setFillColor(MUTED)
    c.setFont("NotoSansKR", 6.5)
    c.drawString(LM, H - 46, "AI 생성 생물학 가설의 독립 계산 감사 — 13편 프리프린트 · 6단계 SOP · 6대 실패 모드 · 자기반증 원장")
    c.drawRightString(W - RM, H - 46, f"PREPRINT v1.0.0 · 업데이트 {BUILT}")
    c.setStrokeColor(RULE_LIGHT)
    c.setLineWidth(0.6)
    c.line(LM, H - 54, W - RM, H - 54)
    c.line(LM, 46, W - RM, 46)
    c.setFillColor(LIGHT)
    c.setFont("NotoSansKR", 5.85)
    c.drawString(LM, 33,
                 f"업데이트: {BUILT}  ·  {VERSION}  ·  Gilboda, Ph.D. · ORCID 0009-0007-7658-6561  ·  CC BY 4.0  ·  컴퓨테이션 프리프린트(동료심사 전 · 습식 실험 없음)")
    c.setFillColor(SLATE)
    c.setFont("NotoSansKR-Bold", 7.6)
    c.drawRightString(W - RM, 32.5, f"{doc.page:02d}")
    c.restoreState()


class PaperDoc(BaseDocTemplate):
    def __init__(self, filename, **kw):
        BaseDocTemplate.__init__(self, filename, pagesize=A4,
                                 leftMargin=LM, rightMargin=RM, topMargin=68, bottomMargin=62,
                                 title=TITLE_KO, author="Gilboda, Ph.D.",
                                 subject="AI 생성 생물학 가설의 독립 계산 감사 — 13편 프리프린트 통합 방법론 프리프린트 v1.0.0",
                                 keywords="AI-generated conjectures; computational audit; AlphaFold 3; template circularity; chain identity; self-falsification; failure-mode taxonomy",
                                 creator="Gilboda, Ph.D.")
        frame_cover = Frame(LM, 56, CONTENT_W, H - 112, id="cover", leftPadding=0, rightPadding=0,
                            topPadding=0, bottomPadding=0)
        frame_body = Frame(LM, 56, CONTENT_W, H - 56 - 56, id="body", leftPadding=0, rightPadding=0,
                           topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[frame_cover], onPage=draw_cover),
            PageTemplate(id="body", frames=[frame_body], onPage=_header_footer),
        ])


# ----------------------------------------------------------------------------
# Korean content tables (all counts read from data)
# ----------------------------------------------------------------------------
def build_tables():
    def c(txt, style="cell", size=None, leading=None):
        return cell(txt, style, size, leading)

    T = {}
    # ---- Table 1 headline (from derived) ----
    rows = [
        ["지표", "값", "비고"],
        ["프리프린트 수 (Concept DOI 기준)", f"{S['corpus_count']}", "11개 Conjecture; 최신 Version DOI 13 · Concept DOI 13; 13/13 Publication/Preprint (스냅샷)"],
        ["Conjecture ID 수", f"{S['conjecture_count']}", "#292는 3편(292-P1, 292-P2, 292-P3)으로 분할"],
        ["AF3 사용 프리프린트", f"{S['papers_with_af3']} / {S['corpus_count']}", "제외 1편: 292-P2 (공개 GWAS 요약통계 재분석, AF3 없음)"],
        ["AF3 jobs (합계 / 고유)", f"{S['af3_jobs_sum']} / {S['af3_jobs_unique']}", "292-P3 WT 5모델이 292-P1 J1 재사용"],
        ["AF3 models (합계 / 고유)", f"{S['af3_models_sum']} / {S['af3_models_unique']}", "job당 5모델; 고유는 재사용 WT job 제외"],
        ["template-free (전면 / 부분 / ON만)", f"{len(S['template_free_full_papers'])} / {len(S['template_free_partial_papers'])} / {len(S['template_on_only_papers'])}", "전면 #279·#270; 부분 #129·#282"],
        ["템플릿 감사 미보고 (ON만)", f"{len(S['template_audit_not_reported_papers'])}", "292-P1, 292-P3, #281, #25"],
        ["AFDB 템플릿 순환 적발", f"{len(S['template_circular_papers'])}", "#279, #270, #129, #282; 비순환 대조 1 (#145); template-informed 3 (#170, #269, #306)"],
        ["셔플·스크램블 음성 대조", f"{len(S['shuffle_control_papers'])}", f"표면·포켓·접촉 유지 {len(S['shuffle_retained_papers'])}편 + 경계 #129"],
        ["삭제(Inactive/DELETED) UniProt", f"{S['deleted_uniprot_total']}", "#170 4, #269 1, #270 1, #145 3"],
        ["has_clash=0.0 vs <2.0 Å (명시 / 경계)", f"{len(S['has_clash_explicit_papers'])} / {len(S['has_clash_borderline_papers'])}", "최소 0.32 Å (#281); 경계 #170 1.62 Å"],
        ["자기반증 원장 항목", f"{S['self_falsification_items_total']}", f"{len(S['self_falsification_papers'])}편; 명시적 가설 철회·하향 {len(S['claim_withdrawal_papers'])}편"],
        ["선행 감사 0건 명시 (범위 한정)", f"{len(S['prior_audit_zero_papers'])}", "우선권 주장 아님; X 미검색; #281·#25는 선행 6팀 기록"],
    ]
    T["headline"] = make_table(rows, [148, 82, 273], font_size=6.75, leading=9.3)

    # ---- Table 2 corpus metadata ----
    rows = [["#", "논문", "Conj.", "저장소", "버전", "Version DOI", "Concept DOI", "발표일", "AF3 jobs / models"]]
    for p in dm["papers"]:
        rows.append([str(p["seq"]), p["paper_id"], p["conjecture"], p["repo_name"], p["version"],
                     p["version_doi"], p["concept_doi"], p["date_released"],
                     f"{p['af3_jobs']} / {p['af3_models']}"])
    rows.append(["", "합계", f"{S['conjecture_count']} conj.", "13 저장소", "", "13 Version DOI", "13 Concept DOI", "",
                 f"{S['af3_jobs_sum']} / {S['af3_models_sum']} (고유 {S['af3_jobs_unique']} / {S['af3_models_unique']})"])
    T["corpus_meta"] = make_table(rows, [16, 36, 28, 113, 26, 88, 88, 43, 65], font_size=5.9, leading=8.0, pad_lr=2.4)

    # ---- Table 3 status matrix (template, shuffle, deleted, has_clash) ----
    tlabel = {"yes_full": "전면 FREE", "partial": "부분 FREE(1/3)", "no": "ON만", "n/a": "AF3 없음"}
    outlabel = {"circular": "순환 적발", "non_circular_control": "비순환 대조", "template_informed_control": "template-informed",
                "audit_not_reported": "감사 미보고", "n/a": "해당 없음"}
    shlabel = {"none": "없음", "n/a": "없음", "composition_matched": "조성 일치", "hydropathy_matched+composition_matched": "조성+소수성",
               "reversed_spacer": "reversed spacer"}
    hclabel = {"explicit": "명시 모순", "borderline": "경계 (#170)", "no_documented": "문서 없음"}
    rows = [["#", "논문", "template-free", "템플릿 감사", "셔플 대조", "삭제 UniProt", "has_clash"]]
    for p in dm["papers"]:
        rows.append([str(p["seq"]), p["paper_id"], tlabel[p["template_free"]], outlabel[p["template_outcome"]],
                     shlabel[p["shuffle_control"]], str(p["deleted_uniprot_count"]),
                     hclabel[p["has_clash_sub2A"]]])
    T["status"] = make_table(rows, [16, 40, 78, 84, 68, 48, 69], font_size=6.1, leading=8.3, pad_lr=2.4)

    # ---- Table 4 SOP (Korean) ----
    rows = [
        ["단계", "목적", "입력", "핵심 연산", "산출물", "게이트 (통과/중단/재실행)", "코퍼스 근거"],
        ["1. 선행감사<br/>(범위 한정 원장)",
         "'독립 감사' 프레이밍의 정직한 근거 확보; 선행 감사가 있으면 프레이밍 전환",
         "Conjecture 원문(페이지·버전·content hash), 공개 인덱스",
         "GitHub 저장소·이슈, Zenodo(차단 시 DataCite), Europe PMC, Crossref, OpenAlex, PostPrint, 일반 웹 검색; KST 시각·쿼리·히트 기록; X는 미검색임을 명시",
         "prior-audit ledger(JSON); 0건이면 '검색 범위 한정·우선권 아님' 문구",
         "선행 감사 ≥1 → 새 발견 주장 금지, 차이만 주장. 0건 → 범위 한정 문구 필수",
         f"8/13 0건 명시; 2/13 선행 6팀(#281·#25); #292 3부작은 선행 구조감사 1편(Rodrigues 2026-12-23, 10.5281/zenodo.25575661) 인용"],
        ["2. 원문재현·<br/>식별자 생존",
         "원문 수치를 1차 공개 레코드에서 다시 계산하고, 인용 식별자의 생존을 확인·복구",
         "GenBank/RefSeq, UniProtKB(entryType), UniParc, AlphaFold DB, PDB, Ensembl/1000G/gnomAD",
         "좌표·삽입/결실 산술, ORF/도메인 경계, HMM bits, 요약 통계 재계산; UniProt Inactive/DELETED 확인 → UniParc·GenBank/RefSeq로 서열 복구; 원문 오류는 '정정'으로 기록",
         "verified_numbers.json; [미확인] 목록; 정정표",
         "서열/식별자 복구 불가 → 대리 서열 명시한 조건부 AF3. 통계 비공개 → 주장에서 제외하고 [미확인]",
         f"삭제 UniProt {S['deleted_uniprot_total']}건 / {len(S['deleted_uniprot_papers'])}편(#170 4, #269 1, #270 1, #145 3); #170 87→strict 51/loose 69; #279 54 vs 67; #281 원문 오류 2건 정정"],
        ["3. 템플릿<br/>순환성 감사",
         "알려진 템플릿을 다시 찾은 것인지, 정말 예측한 fold인지 구분",
         "AlphaFold DB v6 mmCIF 템플릿 레코드; AF3 입력 useStructureTemplate; AF3 template-hit 목록",
         "AFDB 템플릿이 주장 fold의 상동체면 순환으로 판정하고 template-free 재검정; template-on/off를 job별 기록; 적중 PDB를 양쪽 chain 확인; 양성 대조만 적중 시 template-informed로 명시",
         "순환성 판정표(편별 템플릿·순환/비순환·template-free 유무)",
         "순환 → template-free 재실행 없이 fold 유사성 주장 금지. template-on에 감사 기록 없음 → [미확인] 또는 소급 감사",
         f"순환 {len(S['template_circular_papers'])}편(#279·#270·#129·#282); 비순환 대조 1(#145); template-informed 3(#170·#269·#306); 감사 미보고 {len(S['template_audit_not_reported_papers'])}편(292-P1·292-P3·#281·#25); 전면 FREE 2·부분 2"],
        ["4. 체인<br/>명시검증 (output mmCIF)",
         "AF3 출력 chain 순서가 입력 JSON 순서와 같다는 착시 제거",
         "출력 mmCIF label_asym_id, 원자 수, 잔기 서열, full-data token 수",
         "모델별 chain id·서열·잔기/원자/token 수 assert; 잔기 번호 오프셋과 pLDDT 관례 명시; 오배정 발견 시 정정 이력 남기고 해당 주장 삭제",
         "chain_map_evidence(JSON)",
         "체인 불일치 → 분석 중단·정정 전 수치 폐기",
         f"오배정 정정 1(#145: B=ATP, RNA=E; 관련 주장 삭제); 출력 mmCIF 명시검증 문서화 {len(S['chain_verification_documented_papers'])}편(#145·#129·#282); #292-P3 오프셋 +27/+26; #269 pLDDT 관례 정정"],
        ["5. 조성/소수성 일치 셔플 &<br/>template-free 자기반증",
         "AF3 신뢰도·접촉 지표가 서열·조성 특이적인지 가름",
         "본 실험 job, 같은 seed/grid의 셔플 job(조성 일치; 막·소수성이면 소수성 일치; 핵산이면 scrambled/reversed), 양성 대조, template-free 복제",
         "사전 정의 지표: ipTM/pTM, chain-pair ipTM, pLDDT, cross-chain PAE_min, 최소 중원자 거리, 포켓 겹침(Jaccard/%); <2.0 Å 접촉을 has_clash=0.0과 대조; (a)-(c) 철회 규칙 적용",
         "짝지은 Δ표, 포켓 겹침표, 최소 거리표, 자기반증 원장",
         "(a) 신뢰도 차이가 닫히거나 (b) 같은 표면/포켓에 붙거나 (c) 촉매 기하를 재현하지 못하면 특이성 주장 금지. <2.0 Å 발견 → has_clash 신뢰 금지",
         f"셔플 {len(S['shuffle_control_papers'])}편: {len(S['shuffle_retained_papers'])}편 표면·포켓·접촉 유지(+경계 #129). has_clash=0.0 vs <2.0 Å 명시 {len(S['has_clash_explicit_papers'])} + 경계 1; 최소 0.32 Å(#281). 가설 철회 {len(S['claim_withdrawal_papers'])}편"],
        ["6. 한계 공개·<br/>버전관리",
         "부정적 결과·한계·미확인을 결과와 같은 등급으로 공개하고, 정정을 버전으로 남김",
         "결과 JSON, 스크립트, 그림, 초안",
         "NOT claimed 목록; [미확인] 회계; Semantic version·Version DOI·Concept DOI·changelog; 패키지 공통 구성; QA 게이트",
         "공개 패키지 QA 체크리스트; SHA-256 매니페스트",
         "QA 실패 → 공개·DOI 발행 보류. 정정은 새 버전으로만",
         f"13/13 공통 패키지 파일; {S['verified_numbers_json_papers_count']}/13 단일 verified_numbers.json(#281 미보유); 13/13 ORCID; 13/13 Publication/Preprint(2026-12-28 12:13 KST 스냅샷)"],
    ]
    T["sop"] = make_table(rows, [52, 58, 62, 128, 48, 77, 78], font_size=5.55, leading=7.65, pad_lr=2.0, top_pad=1.5, bottom_pad=1.5)

    # ---- Table 5 matrix ----
    short = ["F1 ID·재현", "F2 템플릿", "F3 체인", "F4 셔플", "F5 has_clash", "F6 자기반증"]
    counts = dm["taxonomy_counts"]
    head = [c("편", "cellh")]
    for j, t in enumerate(counts):
        head.append(c(f"{short[j]}<br/>({t['n_documented']}✓" + (f" +{t['n_partial']}◐" if t["n_partial"] else "") + ")", "cellhc"))
    rows = [head]
    glyph = {2: "●", 1: "◐", 0: "○", -1: "—"}
    for p in dm["papers"]:
        row = [c(f"<b>{p['paper_id']}</b>", "cellf", 6.3, 8.6)]
        for v in p["taxonomy"]:
            colhex = {2: "#1B2A41", 1: "#8A6A2C", 0: "#54657A", -1: "#8A97A8"}[v]
            row.append(c(f'<font color="{colhex}">{glyph[v]}</font>', "cellc", 10.2, 11.5))
        rows.append(row)
    T["matrix"] = make_table(rows, [52, 75, 75, 75, 75, 75, 76], font_size=6.2, leading=8.3, pad_lr=2.2)
    T["matrix_note"] = ("● 명시(문서화) · ◐ 부분·경계 · ○ 미문서 · — 해당 없음(292-P2는 AF3 없음). 상단 헤더의 ✓/◐는 편별 문서화/부분 건수. "
                        "12/13편이 최소 1개 유형을 문서화(292-P2 제외).")

    # ---- Table 6 failure-mode taxonomy ----
    tc = {t["code"]: t for t in counts}
    rows = [
        ["유형", "정의", "탐지 검사", "코퍼스 사례 (검증 수치)", "문서화 / 부분", "권고 조치"],
        ["F1. ID·재현 격차",
         "UniProt 삭제/비활성, 비공개 원문 통계로 원문 수치 재현 불가",
         "UniProt entryType; UniParc/RefSeq/GenBank 상태; 원문 통계 재계산",
         f"{S['deleted_uniprot_total']}건 삭제 / {len(S['deleted_uniprot_papers'])}편(#170 4/6, #269 1, #270 1, #145 3/5); #170 87→51/69; #279 54 vs 67; #269 짝 σ 누락; 대규모 census 통계 [미확인]",
         f"{tc['F1']['n_documented']} / {tc['F1']['n_partial']}",
         "UniParc/GenBank로 복구; 통계는 [미확인]으로 분리; '재현 격차'와 '오류' 구분"],
        ["F2. 템플릿 순환성",
         "AFDB/AF3 템플릿이 주장 fold의 상동체여서 유사성이 순환",
         "AFDB template records; useStructureTemplate; AF3 template hits",
         f"순환 {len(S['template_circular_papers'])}편(#279·#270·#129·#282); 비순환 대조 1(#145); template-informed 3(#170·#269·#306); 감사 미보고 {len(S['template_audit_not_reported_papers'])}편",
         f"{tc['F2']['n_documented']} / {tc['F2']['n_partial']}",
         "순환 판정 시 template-free 재실행 없이 fold 유사성 주장 금지"],
        ["F3. 체인 재배열 착시",
         "AF3 출력 chain 순서가 입력 JSON과 달라 분석 단위를 오배정",
         "출력 mmCIF label_asym_id·서열·token 수 assert; 번호 오프셋·pLDDT 관례",
         "오배정 정정 1(#145: chain B=ATP, RNA=E; 관련 주장 삭제); 명시 검증 3(#145·#129·#282); #292-P3 +27/+26; #269 pLDDT 관례",
         f"{tc['F3']['n_documented']} / {tc['F3']['n_partial']}",
         "모델별 chain assert를 코드로 강제; 오배정 시 수치 폐기"],
        ["F4. 셔플에도 유지되는 표면/포켓/거리 착시",
         "조성·소수성 셔플·scramble도 같은 포켓/표면에 붙거나 접촉 지표가 유지",
         "짝지은 ipTM/pLDDT/PAE Δ; 포켓 겹침(Jaccard/%); 촉매 잔기–기질 기하",
         f"{len(S['shuffle_retained_papers'])}/8 셔플 편(+경계 #129): #170 포켓 겹침 51.6–71.0%; #145 같은 PPR concave face·k=+1; #269 scrambled σ 127–199 접촉쌍; #282 scrambled guide가 R395/E423 4/5에서 2.12–4.72 Å; #306 같은 β-sheet edge·촉매 6–9 Å 붕괴; #270 decoy 59–121 접촉쌍; #25 소수성 셔플 0.35/0.33/0.33·같은 groove 4/5",
         f"{tc['F4']['n_documented']} / {tc['F4']['n_partial']}",
         "접촉 수·최소 거리 단독 금지; 포켓 겹침·촉매 기하·셔플 일치 시 특이성 철회"],
        ["F5. has_clash=0.0 vs <2.0 Å",
         "AF3 요약 플래그가 국소 원자 겹침을 반영하지 못함",
         "실행 출력 전 모델 최소 중원자 거리·<2.0/1.5/1.0 Å 쌍 수 스캔",
         f"명시 {len(S['has_clash_explicit_papers'])}편(#281 0.32 Å; #25 1.79/1.83; #269 0.52–1.94; #270 1.26–2.48; #145 0.47–1.64; #129 0.61–1.33; #282 0.56–1.61); 경계 #170 1.62 Å",
         f"{tc['F5']['n_documented']} / {tc['F5']['n_partial']}",
         "has_clash=0.0을 '충돌 없음'으로 쓰지 않음; 최소 거리·쌍 수 병기; 외부 clash rescoring은 [미확인]"],
        ["F6. 자기반증 철회",
         "보존도·셔플·대조군·척도 재검정으로 자신의 가설을 철회·하향",
         "phyloP/보존도; shuffled 대조; Cβ-deleted/backbone-only 대조; 외부 척도 재검",
         "6편: #281(75-aa 도메인 기각·294/296 미스센스 기각·키메라), #25(서열 특이성 철회), #170(포켓 특이성 철회), #145(PPR-code 특이성 미성립), 292-P1(Arg403 릴레이→스테이플), 292-P3(3.7× 역설 자기반증)",
         f"{tc['F6']['n_documented']} / {tc['F6']['n_partial']}",
         "철회·정정을 changelog로 남기고 제목·초록·결론에서 하향"],
    ]
    T["taxonomy"] = make_table(rows, [52, 66, 60, 196, 34, 95], font_size=5.6, leading=7.7, pad_lr=2.0, top_pad=1.5, bottom_pad=1.5)

    # ---- Table 7 self-falsification ledger ----
    rows = [
        ["편", "철회·하향한 주장", "증거", "생존한 주장"],
        ["292-P1", "Arg403 릴레이 축 / NADPH gate-opening / NPB 6-mer 표면 패치",
         "Arg403 SASA 0.0 Å², 5 후보 H-bond, 3곳 단절; gate J2 3.93–4.71 Å vs J3 4.30–4.48 Å; MSA 보존도 42.6% vs 94.6%",
         "밀폐 챔버(0/200), ERp90 스캐폴드, 매몰형 polar loop staple"],
        ["292-P3", "3.7× effect-size paradox (dominant-negative / co-ERAD 필요성)",
         "GTEx v10 whole-blood β −0.184 vs INTERVAL −0.645 → obs/pred 0.68 (z +1.25); 조직 d50 모델 obs/pred 0.56–1.26",
         "비 3.71, A180G–T186P 독립(r² 0.00010), Trx2 코어 가교, M1(접힘/안정성)"],
        ["#281", "75-aa 결실=구조 도메인 결실 / 294S·296A=기능 미스센스 / '6팀 아무도 언급 안 함'",
         "pLDDT 33.63, 100% <50; phyloP 6.7th / 3.1st percentile; Thale SRL_932.fasta 키메라",
         "4-C 결실 하플로타입 99.84% cis; 296A는 분리 가능한 재조합 class(9.75% 5-C); 3D 복합체 음성(ipTM 0.15–0.23)"],
        ["#25", "서열 특이적 confidence 분리",
         "소수성 일치 셔플 #2 ipTM 0.35/0.33/0.33·같은 groove 4/5; paired +0.056 ipTM",
         "조성 일치 셔플 #1 대비 분리; D37–K328 5/5(원본, salt bridge 3/5); 물고기 dhrsx 재현 실패 보고"],
        ["#170", "AF3 포켓 위치 특이성",
         "SHF 같은 포켓 51.6–71.0% 겹침, Jaccard 0.444–0.808",
         "NAT 약한 우세(ipTM +0.052, pLDDT +5.69, 5/5); 3-gene cassette; 4/6 UniProt 삭제 복구"],
        ["#145", "PPR-code 서열 특이성 / 'shuffle이 RNA pair ipTM을 뒤집는다'",
         "shuffle 같은 PPR concave face; 설계 RNA k=+1; code H-bond 2–6개",
         "2W01 fold similarity(비순환); ATP/Mg 촉매 위치 10/10; 설계 RNA interface 소폭 우세 5/5"],
    ]
    T["selffals"] = make_table(rows, [34, 110, 185, 174], font_size=6.1, leading=8.3, pad_lr=2.4)

    # ---- Table 8 has_clash 8 papers ----
    T["hasclash"] = make_table(
        [["편", "상태", "최소 거리 (Å)", "조건·쌍 수 상세 (원장 has_clash_detail)"]]
        + [[p["paper_id"], "명시" if p["has_clash_sub2A"] == "explicit" else "경계", f"{p['min_heavy_atom_A']:.2f}", p["has_clash_detail"]]
           for p in sorted([q for q in dm["papers"] if q["min_heavy_atom_A"] is not None], key=lambda q: q["min_heavy_atom_A"])],
        [26, 30, 48, 399], font_size=6.0, leading=8.2, pad_lr=2.2)
    T["hasclash_note"] = "명시 7편 + 경계 1편(#170, 원문이 충돌 이상치로 명명하지 않음). 최소값 0.32 Å (#281 473 complex m4)."

    # ---- Table 9 deleted UniProt ----
    rows = [
        ["편", "Accession", "UniParc", "복구 근거"],
        ["#170", "A0A7C5G353", "[미확인]", "AFDB v6 mmCIF 496 aa"],
        ["#170", "D9PLQ0", "[미확인]", "AFDB v6 mmCIF 267 aa"],
        ["#170", "A0A0Q9L7W7", "[미확인]", "AFDB v6 mmCIF 463 aa"],
        ["#170", "A0A357KMR9", "[미확인]", "AFDB v6 mmCIF 428 aa"],
        ["#269", "A0A1F6CQV8", "UPI0008C55A8F", "GenBank OGG51546.1 = AFDB 서열 일치"],
        ["#270", "A0A1I2WKQ9", "UPI0008EF530F", "RefSeq WP_090445769.1 (654 aa, 100% 일치)"],
        ["#145", "A0A7W1BZL2", "UPI0017A2F2CB", "UniParc/AFDB 446 aa"],
        ["#145", "A0A7G9Z1B8", "UPI0000441622", "UniParc/AFDB 752 aa"],
        ["#145", "A0A8B3S473", "UPI0010B5412D", "UniParc/AFDB 492 aa"],
    ]
    T["deleted"] = make_table(rows, [30, 78, 90, 305], font_size=6.3, leading=8.5, pad_lr=2.5)

    # ---- Appendix B1 / B2 ----
    rows1 = [["#", "논문", "요약명", "핵심 결론 (key_conclusion_ko)"]]
    for p in inv["papers"]:
        rows1.append([str(p["seq"]), f"<b>{p['paper_id']}</b>", p["short_name"], p["key_conclusion_ko"]])
    T["B1"] = make_table(rows1, [16, 38, 104, 345], font_size=5.85, leading=8.0, pad_lr=2.2, top_pad=1.5, bottom_pad=1.5)

    rows2 = [["#", "논문", "정직한 한계 (honest_limitations_ko)", "자기반증 원장 (self_falsification)"]]
    for p in inv["papers"]:
        sf = " | ".join(p["self_falsification"]) if p["self_falsification"] else "—"
        rows2.append([str(p["seq"]), f"<b>{p['paper_id']}</b>", p["honest_limitations_ko"], sf])
    T["B2"] = make_table(rows2, [16, 38, 230, 219], font_size=5.7, leading=7.8, pad_lr=2.2, top_pad=1.5, bottom_pad=1.5)

    # ---- Appendix A queue (Korean from PLAN §7.2) ----
    q = [
        ["후보", "주제", "상태 (스냅샷)", "AF3 실행", "메모"],
        ["<b>#202</b>", "phage tRNA 삽입물 PD-(D/E)XK 뉴클레아제 (125 aa YP_009788421.1 / A0A288TXW0)",
         "Phase 1 완료(12-28 12:11 KST); 0팀; AFDB 모델 없음(순환성 0)", "입력 10종 준비·미제출",
         "14번째 1순위 후보; tRNA 73 nt, 삽입물 463 nt, 2OST 대조; 결정력 4.5/5"],
        ["#137", "Asgard(Heimdallarchaeaceae) TPR repeat + 22-aa peptide",
         "Phase 1 완료(12-27 14:52 KST); 원문 accession 0건 → 50게놈에서 39쌍 재구성",
         "1 job 5 models 실행: ipTM 0.24–0.25, 22-aa pLDDT 24.8–28.7 → 음성", "프리프린트 없음"],
        ["#320", "64-aa small protein + guide RNA primer",
         "Phase 1 완료(12-27 16:26 KST); guide/PAM·residue 7 좌표 미재현(원문 비공개)",
         "1 job 5 models 실행(12-28 11:40): ipTM 0.15, pTM 0.36 → 음성",
         "UniProt A0A1W9S82 Inactive/DELETED; guide/PAM 비공개로 조건부"],
        ["#217", "육상식물 PF14476 × 세균 SLATT",
         "Phase 1 완료(12-27 15:14 KST); AFDB 템플릿 비순환; SLATT_4 TM 0.62–0.68 vs BAR 대조 0.62–0.63(나선 번들 수준)",
         "5 inputs 준비·미제출", "결정력 2.5/5; 원문 14/14,287 목록 비공개"],
        ["#315", "세균 XPB + p52 유사 단백질",
         "Phase 1 완료(12-27 12:55 KST); 원문 자체가 3개 co-folding 도구에서 음성",
         "2 inputs 준비·미제출", "AF3 가성비 낮음; Phase 1만으로는 프리프린트 얇음"],
        ["#234", "두 팔 zinc-finger 뉴클레아제 (DUF4379–Vsr–DUF4379)",
         "Phase 1 완료(12-28 06:08 KST); 원문 예측 half-site 서열 비공개",
         "7 inputs 준비·미제출", "결정력 3/5; 합성 대리 DNA로 서열 특이성 검정 불가"],
    ]
    T["queue"] = make_table(q, [24, 132, 132, 100, 115], font_size=5.9, leading=8.0, pad_lr=2.2)
    return T


def build_story():
    T = build_tables()
    st = [NextPageTemplate("body"), Spacer(1, 1), PageBreak()]

    # ================= Abstract + doc info =================
    st.append(Paragraph('<font name="NotoSansKR-Bold" size="8" color="#8C6A2C">ABSTRACT · 초록</font>',
                        ParagraphStyle("ab_label", fontName="NotoSansKR-Bold", fontSize=8.5, leading=11,
                                       textColor=GOLD_DARK, spaceAfter=2)))
    st.append(Paragraph("초록", S_["h1"]))
    st.append(Rule(64, 2.2, NAVY, 2, 9, "left"))
    st.append(Spacer(1, 4))
    st.append(P(
        "<b>배경.</b> 공개 conjecture 플랫폼에는 AI 생성 생물학 가설이 수백 건 공개되어 있고, 그중 다수는 구조예측(특히 AlphaFold 3, AF3)의 "
        "신뢰도 수치를 핵심 근거로 삼는 짧은 프리프린트다. 이런 가설의 독립 감사는 대체로 즉석에서 이뤄지며, "
        "가설을 만들게 한 도구를 검증에도 그대로 쓰는 순환 위험이 있다.", "abstract"))
    st.append(P(
        "<b>목적.</b> 2026년 12월 26일부터 28일까지 공개된 13편 Zenodo 프리프린트(11개 Claude Conjecture)를 전수 재검증해 얻은 "
        "재사용 가능한 감사 프로토콜, 6대 실패 모드 택소노미, 정량 코퍼스 기록을 정리한다.", "abstract"))
    st.append(P(
        f"<b>방법·결과.</b> 12편이 AF3를 사용해 <b>{S['af3_jobs_sum']} jobs · {S['af3_models_sum']} models</b>"
        f"(고유 <b>{S['af3_jobs_unique']} jobs · {S['af3_models_unique']} models</b>; 재사용 WT 1 job 제외)를 보고했고, "
        f"13편 모두 최신 Version DOI와 Concept DOI를 가지며 스냅샷 시점에 Zenodo 자원 유형 Publication/Preprint였다. "
        "우리는 명시적 중단·재실행 게이트가 있는 <b>6단계 감사 SOP</b>를 정의한다: ① 범위 한정 선행감사 원장, "
        "② 원문재현·식별자 생존, ③ 템플릿 순환성 감사, ④ 출력 mmCIF 체인 명시검증, ⑤ 조성/소수성 일치 셔플·template-free 자기반증, "
        "⑥ 한계 공개·버전관리. <b>6대 실패 모드</b>의 코퍼스 계수는 다음과 같다: "
        f"삭제 UniProt·재현 격차 {S['deleted_uniprot_total']}건/{len(S['deleted_uniprot_papers'])}편, "
        f"템플릿 순환 {len(S['template_circular_papers'])}편·비순환 대조 {len(S['template_non_circular_control_papers'])}편·template-informed 대조 "
        f"{len(S['template_informed_control_papers'])}편·감사 미보고 {len(S['template_audit_not_reported_papers'])}편, "
        f"체인 오배정 정정 {len(S['chain_misassignment_corrected_papers'])}편(출력 mmCIF 명시검증 {len(S['chain_verification_documented_papers'])}편), "
        f"셔플에도 표면·포켓·접촉 유지 {len(S['shuffle_retained_papers'])}/8편(+경계 1편), "
        f"<code>has_clash=0.0</code>과 <2.0 Å 중원자 접촉의 모순 {len(S['has_clash_explicit_papers'])}편 명시 + 경계 1편(최소 0.32 Å), "
        f"자기반증 철회·하향 {len(S['claim_withdrawal_papers'])}편(원장 {S['self_falsification_items_total']}건/{len(S['self_falsification_papers'])}편). "
        "초기 4편의 프로토콜 드리프트도 기록한다.", "abstract"))
    st.append(P(
        "<b>결론.</b> 재현 가능한 감사란 모든 보고 수치가 공개 기록, 버전이 붙은 출력 파일, 그리고 명시된 결정 규칙으로 추적되는 감사다. "
        "이 논문은 방법론 기록이며 우선권 주장도, 실험적 검증도 아니다. 13편 모두 컴퓨테이션 기반이고 동료심사 전이다.", "abstract"))
    st.append(Spacer(1, 2))
    st.append(P("<b>키워드:</b> AI 생성 가설 · 연구 감사 · AlphaFold 3 · 템플릿 순환성 · 체인 동일성 · 음성 대조 · 자기반증 · "
                "프리프린트 재현성 · 실패 모드 택소노미 · 방법론", "kw"))
    st.append(Spacer(1, 8))

    docinfo = [
        ["항목", "값"],
        ["제목", "AI 생성 생물학 가설의 독립 계산 감사: 13편 프리프린트에서 도출한 6단계 감사 프로토콜, 실패 모드 택소노미, 자기반증 원장"],
        ["저자 · ORCID", "Gilboda, Ph.D. · ORCID 0009-0007-7658-6561 · @gilboda1"],
        ["버전 · 자원 유형", f"{VERSION} · <b>프리프린트(Preprint)</b> — 컴퓨테이션 기반, 동료심사 전, 습식 실험 없음, 신규 AF3 작업 없음 · 로컬 git 저장소 <code>publish/ai-conjecture-audit-methodology/</code>"],
        ["상태", "로컬 프리프린트 패키지 v1.0.0 (2026-12-28) — 외부 push·Release·Zenodo 미수행"],
        ["<b>업데이트</b>", f"<b>업데이트: {BUILT}</b>"],
        ["코퍼스 스냅샷", f"{SNAP} — 이 시각 이후 <code>publish/*</code> 버전이 바뀌면 재집계 필요"],
        ["코퍼스", f"{S['corpus_count']}편 / {S['conjecture_count']} Conjecture · Concept DOI 13 · 최신 Version DOI 13 · 13/13 Publication/Preprint (스냅샷)"],
        ["AF3 규모", f"{S['papers_with_af3']}편 사용 · {S['af3_jobs_sum']} jobs / {S['af3_models_sum']} models (고유 {S['af3_jobs_unique']} / {S['af3_models_unique']}; 292-P3 WT 5모델 = 292-P1 J1 재사용) · 292-P2는 AF3 없음"],
        ["템플릿 · 셔플", f"전면 FREE {len(S['template_free_full_papers'])}(#279·#270) · 부분 {len(S['template_free_partial_papers'])}(#129·#282) · ON만 {len(S['template_on_only_papers'])} · 순환 {len(S['template_circular_papers'])} · 비순환 대조 {len(S['template_non_circular_control_papers'])} · template-informed {len(S['template_informed_control_papers'])} · 감사 미보고 {len(S['template_audit_not_reported_papers'])} · 셔플 {len(S['shuffle_control_papers'])}편"],
        ["라이선스", "텍스트·표·그림·문서·스크립트 CC BY 4.0 · 파생 데이터 CC BY 4.0 · AF3 파생 수치는 AlphaFold Server Output Terms of Use"],
        ["정직성 고지", "우선권 주장 아님(0건 문구는 검색 범위 한정, X 미검색). 부록 A의 6건은 모든 합계에서 제외. 공개 자료가 없어 재현하지 못한 값은 [미확인]으로 유지. 단일 감사자·단일 파이프라인·습식 실험 없음."],
    ]
    st.append(table_block("", "문서 정보", make_table(docinfo, [82, 421], font_size=6.65, leading=8.9)))
    verhist = [
        ["버전", "발행일 · 업데이트", "내용"],
        ["<b>v1.0.0</b>", f"2026-12-28<br/><b>업데이트: {BUILT}</b>",
         "초판(로컬 프리프린트 패키지 <code>publish/ai-conjecture-audit-methodology/</code>). 13편 코퍼스 원장 전수 재검증, 6단계 감사 SOP, 6대 실패 모드 택소노미, 자기반증 원장, "
         "그림 5장(300 dpi PNG+PDF), 표 9종(자동 생성), 영문 원고(MANUSCRIPT.md), 국문 PDF(MANUSCRIPT_KO.pdf), 부록 A 확장 대기열, 13편 Version/Concept DOI 참고문헌."],
        ["—", f"<b>{BUILT}</b>",
         "문서 최종 업데이트 시각 — 표지·문서정보표·모든 페이지 머리글/꼬리글·버전 이력에 동일 기재. 스냅샷 2026-12-28 12:23 KST."],
    ]
    st.append(table_block("", "버전 이력", make_table(verhist, [40, 120, 343], font_size=6.65, leading=8.8)))

    # ================= Ⅰ. 서론 =================
    st.extend(h1("Ⅰ", "서론"))
    st.append(P(
        "AI 보조 가설 생성은 개인 초안을 넘어 공개·타임스탬프가 붙은 등록부로 옮겨 왔다. Claude Conjectures 플랫폼의 2026-12-28 05:44 KST 스냅샷에는 "
        "카탈로그 270건, 상태 Open 237건, 독립 감사 팀이 아직 기록되지 않은 풀 76건이 있었다[15]. 이런 항목들은 가벼운 메모가 아니다. 전형적인 conjecture는 "
        "단백질 패밀리·유전체 좌위·구조 fold를 지목하고, 서열 분석·보존도 계수·예측 복합체를 동반한다. 사흘(2026-12-26~28) 동안 같은 1인 분석 "
        "파이프라인이 이 가설 11개를 다룬 Zenodo 프리프린트 13편을 만들어 보관했다[1]–[13]. 규모가 핵심이다. 가설이 검증 가능한 속도보다 빠르게 "
        "생산된다면, 검증 단계 자체가 명시적이고 반복 가능하며 보고 가능해야 한다.", "body"))
    st.append(P(
        "독립 계산 감사는 세 가지 체계적 위험에 맞닥뜨린다. 첫째는 <b>증거의 순환성</b>이다. AlphaFold Database(AFDB) 모델이나 AF3 작업은 "
        "주장하는 fold의 상동체인 템플릿을 되찾을 수 있어, 높은 신뢰도 점수가 '알려진 패밀리가 자기 자신과 닮았다'는 사실만 확인해 줄 수 있다. "
        "둘째는 <b>식별자·레코드 소실</b>이다. conjecture가 인용한 UniProt accession이 Inactive/DELETED일 수 있고, 유전체 좌표가 참조 조립본과 "
        "맞지 않을 수 있으며, 요약 통계가 비공개 목록에 기대 있을 수 있다. 셋째는 <b>신뢰도·접촉 지표의 과대해석</b>이다. AF3는 "
        "<code>has_clash = 0.0</code>을 보고하면서도 국소 중원자 거리는 2.0 Å 훨씬 아래로 떨어질 수 있고, 양성 대조나 셔플 서열이 설계 결합체와 "
        "같은 포켓에 앉을 수 있으며, 한 seed의 5모델은 독립 실험이 아니다. 더 미묘한 위험은 <b>평가자 정렬</b>이다. conjecture를 낳게 한 구조예측 "
        "도구가 그것을 검증하는 유일한 도구인 경우가 많다.", "body"))
    st.append(P(
        "개별 conjecture 감사 보고는 대체로 자기완결적이고 제각각이다. 부족한 것은 또 하나의 사례 보고가 아니라, 감사를 conjecture 사이에서 "
        "비교 가능하게 만들고, 진짜 불일치와 미확인을 같은 언어로 구분하고, 감사자 스스로 철회한 주장까지 기록하게 하는 <b>공유 프로토콜과 공통 "
        "원장</b>이다. 우리는 모델 비판이나 재현성 연구 일반의 선행성을 주장하지 않는다. 대신 13편 감사를 함께 재검토했을 때 실제로 어떤 절차가 "
        "나왔고 어떤 실패가 반복됐는지 묻는다.", "body"))
    st.append(P(
        "이 논문의 기여는 다음 다섯 가지다: (i) 13편 감사에서 사후 재구성한 <b>6단계 감사 SOP</b>(입력·산출물·게이트), (ii) 명시·경계 모순을 "
        "구분한 <b>6대 실패 모드 택소노미</b>와 실증 계수, (iii) <b>13편·11 Conjecture·43 AF3 jobs·215 models(고유 42 jobs·210 models)</b>의 "
        "정량 코퍼스 기록, (iv) 23건/11편의 큐레이션 <b>자기반증 원장</b>(이 중 6편이 가설을 명시적으로 철회·하향), 그리고 (v) 원장·표·그림 5장·"
        "스크립트·체크섬을 담은 <b>재현 가능한 데이터·빌드 패키지</b>다.", "body"))
    st.append(P(
        "범위는 의도적으로 좁다. Concept DOI가 있고 2026-12-26~28에 한 파이프라인에서 나온 13편만 분석하며, 진행 중인 후보 6건은 부록 A에만 "
        "두고 모든 코퍼스 합계에서 제외한다. 감사된 어떤 가설의 생물학적 참·거짓도 단정하지 않고, AF3 신뢰도를 결합 친화도나 촉매 증거로 "
        "제시하지 않으며, 우선권 주장도 하지 않는다. 코퍼스의 '선행 감사 0건' 문구는 명시된 날짜에 검색한 공개 인덱스 범위 한정이며 X(Twitter)는 "
        "검색하지 않았다. 감사된 13편은 모두 컴퓨테이션 기반이고 동료심사 전이다.", "body"))

    # ================= Ⅱ. 방법 =================
    st.extend(h1("Ⅱ", "방법"))
    st.extend(h2("2.1 코퍼스 정의, 포함과 제외"))
    st.append(P(
        f"코퍼스 단위는 <b>Concept DOI 1개 = 프리프린트 1편</b>이다. 원장[1]–[13]의 13편 전부는 (a) 스냅샷({SNAP})까지 Zenodo Concept DOI와 최신 "
        f"Version DOI가 있고, (b) 2026-12-26~28에 공개됐으며, (c) 같은 1인 분석 파이프라인에서 나와 보고 관례를 같은 기준으로 비교할 수 있을 때 "
        f"포함했다. Conjecture #292는 프리프린트 3편(292-P1, 292-P2, 292-P3)으로 분할돼 코퍼스 행은 3개지만 Conjecture ID는 1개이고, 나머지 10편은 "
        f"각각 별개 Conjecture를 다뤄 <b>{S['corpus_count']}편 / {S['conjecture_count']} Conjecture</b>가 된다. 1편(292-P2)은 공개 GWAS 요약통계 "
        f"재분석으로 AF3가 없다({S['papers_without_af3']}/{S['corpus_count']}). 나머지 {S['papers_with_af3']}편이 AF3를 사용했다.", "body"))
    st.append(P(
        "진행 중인 후보 6건(#202, #137, #320, #217, #315, #234)은 Phase 1 결과가 있고 두 건은 부분 AF3 실행이 있지만 프리프린트 DOI가 없다. "
        "모든 합계에서 제외하고 가상의 v1.1 확장 대기열로 부록 A에만 뒀다. 스냅샷 시점에 13/13편이 Zenodo에서 자원 유형 "
        "<b>Publication / Preprint</b>였고, 최신 Version DOI와 Concept DOI를 각각 1개씩 가지며, 13개 <code>CITATION.cff</code> 모두 "
        "버전·발행일·DOI 3항 대조를 통과했다.", "body"))
    st.extend(h2("2.2 6단계 감사 프로토콜 (SOP)"))
    st.append(P(
        "SOP는 13편 패키지에 실제로 기록된 절차에서 재구성했으며 <b>표 4</b>에 요약했다. 각 단계는 목적·입력·핵심 연산·산출물·게이트로 정의한다. "
        "게이트는 진행/중단/재실행을 결정한다: ① 범위 한정 선행감사 원장, ② 원문재현·식별자 생존, ③ 템플릿 순환성 감사, ④ 출력 mmCIF 체인 "
        "명시검증, ⑤ 조성/소수성 일치 셔플·template-free 자기반증, ⑥ 한계 공개·버전관리.", "body"))
    st.extend(table_split("4", "6단계 감사 SOP: 입력·산출물·게이트 (생성 표)", T["sop"],
                          note="모든 계수는 data/derived_metrics.json과 data/aggregate_stats.json에서 생성. 게이트는 통과/중단/재실행 조건을 뜻한다."))
    st.extend(h2("2.3 코퍼스 계수 규칙"))
    st.append(P(
        "모든 코퍼스 계수는 <code>data/corpus_13_inventory.json</code>·<code>data/aggregate_stats.json</code>에서 스크립트로 계산하고 각 프리프린트의 "
        "<code>CITATION.cff</code>·<code>MANUSCRIPT.md</code>와 교차확인했다.", "body"))
    st.append(P(
        "• <b>AF3 job·model:</b> job은 완료된 AlphaFold Server 작업이다. 준비만 하고 미제출한 입력 JSON은 합계에서 제외하고 별도 목록"
        f"(<code>papers_with_unsubmitted_inputs</code>, {len(S['papers_with_unsubmitted_inputs'])}편)에 둔다. model은 보고된 실행 모델(job당 5모델)로 "
        f"합계 {S['af3_models_sum']}, <b>고유</b> {S['af3_models_unique']}는 292-P3 WT job이 292-P1 J1의 5모델을 재사용한 것을 제외한 값이다. "
        f"jobs 합계 {S['af3_jobs_sum']}, 고유 {S['af3_jobs_unique']}.<br/>"
        "• <b>template-free:</b> 모든 AF3 job이 <code>useStructureTemplate: false</code>면 <code>yes_full</code>, 일부면 <code>partial</code>"
        "(#129·#282 각 1/3), 전부 ON이면 <code>no</code>, AF3 없으면 <code>n/a</code>.<br/>"
        "• <b>템플릿 감사 결과:</b> <code>circular</code>(AFDB 템플릿이 주장 fold의 상동체), <code>non_circular_control</code>(템플릿이 무관한 fold), "
        "<code>template_informed_control</code>(양성 대조만 템플릿 적중, 비대칭), <code>audit_not_reported</code>(template ON이나 적중 기록 없음).<br/>"
        "• <b>셔플 대조:</b> 조성 일치 아미노산/뉴클레오타이드 셔플, #25의 소수성 일치 block 셔플, #282의 reversed-spacer guide.<br/>"
        "• <b>삭제 UniProt:</b> 프리프린트가 UniProtKB <code>Inactive/DELETED</code>로 명시한 accession. UniParc-only와 유전자 결실은 제외.<br/>"
        "• <b>has_clash 모순:</b> 원문이 <code>has_clash=0.0</code>과 <2.0 Å 중원자 거리의 공존을 명시적으로 기록하면 <code>explicit</code>, "
        "표에 최소 거리만 있고 충돌 이상치로 명명하지 않으면 <code>borderline</code>.<br/>"
        "• <b>자기반증 원장:</b> 프리프린트 스스로 철회·하향·기각한 주장·해석(changelog·결론 포함, 음성 결과 공개·정정 포함). 특히 가설을 명시적으로 "
        f"철회·하향한 편이 {len(S['claim_withdrawal_papers'])}편이다. 원문 Conjecture의 오류 지적은 별도의 '정정'으로 기록한다.", "body"))
    st.extend(h2("2.4 구조 지표와 순환성 정의"))
    st.append(P(
        "프리프린트가 보고한 재계산 값을 그대로 사용한다: ipTM·pTM, chain-pair ipTM, Cα 또는 all-atom pLDDT(비교마다 관례 명시), chain-pair PAE 최소, "
        "사슬 간 최소 중원자 거리, 2.0/1.5/1.0 Å 미만 원자쌍 수, 포켓 겹침(Jaccard 또는 기준 포켓 대비 %), 촉매 잔기–기질 거리. AFDB 템플릿이 "
        "주장 fold의 같은 패밀리·fold에 속하면, template-free AF3나 동등한 대조가 뒷받침하지 않는 한 <b>템플릿 순환</b>으로 판정한다. test 펩타이드가 "
        "아니라 양성 대조만 상동체 템플릿에 맞은 template-ON 작업은 de novo 증거가 아니라 <b>template-informed</b>로 기록한다.", "body"))
    st.extend(h2("2.5 통계 처리와 설계의 한계"))
    st.append(P(
        "한 AF3 job이 만든 5모델은 한 seed를 공유하므로 <b>독립 생물학적 반복이 아니다</b>. 모든 범위는 모델 간 최소–최대 기술통계이고, "
        "#25의 sign test p = 0.0625 같은 값도 서술적이다. 서열·템플릿·리간드가 다른 job을 합쳐 추론 통계를 내지 않는다. 비공개이거나 재현하지 못한 "
        "원문 통계는 <code>[미확인]</code>으로 보고하고 대체값을 넣지 않는다. 13편은 한 파이프라인의 편의 표본이며 단일 저자가 감사했으므로 "
        "무작위 표본이 아니다(§4.4).", "body"))
    st.extend(h2("2.6 데이터·코드 재현성"))
    st.append(P(
        "원장·집계 3파일은 <code>research/methodology-paper-13/</code>의 바이트 동일 사본이며 빌드 스크립트가 SHA-256을 검증해 기록한다. 대화형 표는 "
        "<code>scripts/02_make_tables.py</code>, 그림 5장은 <code>scripts/03_make_figures.py</code>, 영문 원고는 <code>scripts/04_build_manuscript_md.py</code>, "
        "국문 PDF는 <code>scripts/06_build_ko_pdf.py</code>가 생성한다. 감사된 프리프린트의 원시 AF3 출력은 재배포하지 않고 이미 공개된 요약 수치만 "
        "원장에 담았다.", "body"))

    # ================= Ⅲ. 결과 =================
    st.extend(h1("Ⅲ", "결과"))
    st.extend(h2("3.1 코퍼스 구성과 집계 규모"))
    st.append(P(
        f"코퍼스는 <b>{S['corpus_count']}편 / {S['conjecture_count']} Conjecture</b>, <b>최신 Version DOI 13개와 Concept DOI 13개</b>다(표 1·표 2). "
        "발표일은 2026-12-26 3편(모두 #292), 2026-12-27 8편, 2026-12-28 2편이다. 스냅샷 시점 13/13편 모두 Publication/Preprint였고 13개 "
        f"<code>CITATION.cff</code> 3항 대조가 원장과 일치했다. AF3는 <b>{S['papers_with_af3']}/{S['corpus_count']}편</b>"
        f"({S['papers_with_af3'] * 100 // S['corpus_count']}%)이 사용했고 예외는 GWAS 요약통계 재분석인 292-P2다. 12편 보고 합계는 "
        f"<b>{S['af3_jobs_sum']} jobs·{S['af3_models_sum']} models</b>, 재사용 WT 1 job(292-P3↔292-P1 J1, 5모델)을 빼면 "
        f"<b>{S['af3_jobs_unique']} jobs·{S['af3_models_unique']} models</b>다(그림 1B–C, 표 2).", "body"))
    st.extend(table_split("1", "검증된 핵심 합계와 계수 메모 (data/aggregate_stats.json)", T["headline"]))
    st.extend(table_split("2", "13편 코퍼스 메타데이터 (Concept DOI 기준 · data/corpus_13_inventory.json)", T["corpus_meta"],
                          note="Version DOI = 이 버전 / Concept DOI = 모든 버전의 최신을 가리키는 DOI. 292-P3 WT 5모델은 292-P1 J1 재사용이므로 고유 합계에서 5를 제외한다."))
    st.append(P(
        f"template-free 상태는 <b>전면 {len(S['template_free_full_papers'])}편(#279·#270)</b>, <b>부분 {len(S['template_free_partial_papers'])}편"
        f"(#129·#282; 각 3 job 중 1개)</b>, <b>ON만 {len(S['template_on_only_papers'])}편</b>, AF3 없음 1편(292-P2)으로 나뉜다. 셔플·스크램블 음성 대조는 "
        f"<b>{len(S['shuffle_control_papers'])}편</b>(#25·#306·#170·#269·#270·#145·#129·#282)에서 실행됐고, 7편은 조성 일치(#25는 소수성 일치 추가), "
        f"#282는 reversed-spacer guide였다. 선행 감사 0건 명시는 <b>{len(S['prior_audit_zero_papers'])}편</b>(검색 공개 인덱스 범위 한정, X 미검색), "
        f"선행 6팀 기록은 #281·#25 2편, #292 3부작은 선행 구조감사 1편(Rodrigues 2026-12-23, 10.5281/zenodo.25575661)[16]을 인용했다.", "body"))
    st.extend(table_split("3", "템플릿·셔플·삭제 UniProt·has_clash 상태 요약 (13편)", T["status"]))
    st.append(figure_block(1, "fig1_pipeline_and_corpus.png",
                           "6단계 감사 SOP와 코퍼스 규모. (A) 게이트가 표시된 6단계 프로토콜, (B) 13편 발표 타임라인(거품 면적=AF3 모델 수; ×=0), "
                           "(C) 편별 AF3 모델 수와 jobs/models 라벨. 합계 43 jobs / 215 models(고유 42 / 210). 출처: data/derived_metrics.json.", width=CONTENT_W))

    st.extend(h2("3.2 템플릿 순환성과 체인 동일성"))
    st.append(P(
        f"<b>템플릿 순환성(F2).</b> 12편 중 7편에서 AFDB 템플릿 감사가 문서화됐고 #306은 부분, 초기 4편(292-P1·292-P3·#281·#25)은 감사 기록이 없었다"
        f"(그림 4A). <b>순환 적발은 {len(S['template_circular_papers'])}편</b>: #279(1TQ6·4LV5·3J8G·2WJG), #270(1ID3·1U35·5Z23·2F8N), "
        "#129(2DPM·2G1P·4RTQ·1YF3), #282(1YWL·1YD6·1ZG2·4XLG). 두 전면 template-free 편(#279·#270)은 이 적발 뒤 "
        "<code>useStructureTemplate: false</code> 재실행으로 응답했다. <b>비순환 대조 1편 #145</b>는 AFDB 템플릿이 PPR-only(4M59·4M57·6ZM6·6XYW·6SGA·6VFK)로 "
        "cyclase 템플릿이 없어 2W01 Cya2 fold 유사도(TM 0.759/0.776)가 비순환이었다. <b>template-informed 양성 대조 3편</b>(#170·#269·#306)은 대조 펩타이드만 "
        "템플릿에 맞았다(#306 VidaL 6VGV/7CFV; #170 tag 6CGR/1RM8·1D5W/5NKZ/2MXZ; #269 σ 6IN7/1OR7/5WUQ/6JCY). 나머지 template-ON 4편은 적중 기록이 "
        "없다(<code>audit_not_reported</code>).", "body"))
    st.append(P(
        "<b>체인 동일성(F3).</b> #145는 첫 파싱이 입력 JSON 순서를 따라 chain B를 RNA로 오배정했으나 출력 mmCIF에서 A=단백질, B=ATP, C=Mg1, D=Mg2, "
        "E=RNA임을 확인하고 '셔플이 RNA pair ipTM을 뒤집는다'는 문장을 삭제했다. 출력 mmCIF 명시검증은 "
        f"<b>{len(S['chain_verification_documented_papers'])}편(#145·#129·#282)</b>에서 문서화됐고, #282는 출력 chain 순서(A=단백질, B=NTS DNA, "
        "C=TS DNA, D=sgRNA)가 입력 순서(단백질, RNA, DNA, DNA)와 다름을 15모델 전수로 확인했다. 부분 관례로 292-P3 잔기 번호 오프셋(ERp90 +27, ERFAD +26)과 "
        "#269 pLDDT all-atom/Cα 관례 정정이 기록됐다.", "body"))

    st.extend(h2("3.3 셔플 대조와 자기반증"))
    st.append(P(
        "<b>셔플에도 유지되는 표면·포켓·접촉 기하(F4).</b> 8편이 셔플·스크램블 대조를 실행했고, <b>7편</b>에서 셔플·스크램블이 (전체 신뢰도가 낮아도) "
        "같은 표면·포켓에 붙거나 같은 접촉 기하를 유지했다(그림 4B–C): #170 셔플 tag가 원본 포켓과 51.6–71.0% 겹침(Jaccard 0.444–0.808); #145 셔플 RNA도 "
        "같은 PPR concave face에 결합(interface ipTM 0.82–0.87 vs 0.90–0.92)하고 설계 RNA는 register k=+1; #269 scrambled σ는 접촉쌍 127–199·salt bridge "
        "30–47을 유지; #282 scrambled guide는 4/5 모델에서 R395/E423을 2.12–4.72 Å로 스침; #306 scramble12는 같은 β-sheet edge에 도킹(ipTM 0.74–0.77)하고 "
        "촉매 기하가 6–9 Å 붕괴; #270 decoy는 59–121 비특이 접촉쌍; #25 소수성 일치 셔플은 ipTM 0.35/0.33/0.33·4/5 같은 groove. 여덟째 #129는 "
        "<b>경계</b>다: scrambled dsDNA는 붕괴(ipTM 0.12–0.14 vs operator 0.35–0.36)했지만 operator-phosphate 접촉 0.61–1.33 Å이 거리 지표의 한계를 드러낸다. "
        "이 8편 중 5편(#25·#170·#145 포함)이 특이성 주장을 명시적으로 철회·하향했다(표 7).", "body"))
    st.append(P(
        f"<b>자기반증 원장(F6).</b> 코퍼스 전체에서 <b>{S['self_falsification_items_total']}건/{len(S['self_falsification_papers'])}편</b>의 자기반증 항목을 "
        f"큐레이션했고, <b>{len(S['claim_withdrawal_papers'])}편(292-P1·292-P3·#281·#25·#170·#145)</b>이 가설을 명시적으로 철회·하향했다(표 7, 그림 5B–C). "
        "23건은 철회 6편의 14건과, 주장 철회 없이 음성 결과·정정을 공개한 5편(#279·#269·#270·#129·#282)의 9건으로 나뉜다. 2편(292-P2·#306)은 항목이 없다. "
        "대표적 철회: #281은 75-aa 구조 도메인 결실 가설과 294S/296A 기능 미스센스 해석을 기각, #25는 소수성 일치 셔플 후 서열 특이적 신뢰도 분리를 철회, "
        "#170은 AF3 포켓 위치 특이성을 철회, #145는 PPR-code 서열 특이성 미성립을 결론, 292-P1은 Arg403 릴레이를 매몰형 polar loop staple로 교체, "
        "292-P3는 3.7× 효과크기 역설을 GTEx v10·INTERVAL 척도로 자기반증했다.", "body"))
    st.append(figure_block(4, "fig4_template_and_shuffle.png",
                           "템플릿 상태와 셔플 음성 대조. (A) 13편의 template-free 상태와 12 AF3 편의 템플릿 감사 결과, (B) 셔플·스크램블 8편 결과"
                           "(7편 표면·포켓·접촉 유지, #129 경계), (C) native vs 셔플·스크램블 짝지은 ipTM 범위(작업당 5모델·1 seed·서술적). "
                           "출처: data/derived_metrics.json.", width=CONTENT_W))
    st.extend(table_split("7", "자기반증 원장 — 철회·하향한 주장과 생존한 주장 (철회 6편)", T["selffals"]))

    st.extend(h2("3.4 신뢰도 vs 물리적 타당성 — has_clash=0.0과 2 Å 미만 접촉"))
    st.append(P(
        f"AF3 요약 플래그와 원자 기하의 직접 모순은 <b>{len(S['has_clash_explicit_papers'])}편(명시, 12 AF3 편의 58%) + 경계 1편(#170, 1.62 Å; "
        f"경계 포함 8/12 = 67%)</b>에서 나타났다(그림 3, 표 8). 각 명시 사례는 <code>has_clash = 0.0</code>과 2.0 Å 미만의 최소 중원자 거리를 함께 "
        "기록한다: #281 0.32 Å(원자쌍 4개 <1.0 Å, 9개 <1.5 Å; 857 complex m3 0.72 Å), #145 0.47–1.64 Å(최대 39쌍 <2 Å), #269 0.52–1.94 Å"
        "(A–C 최대 48쌍), #282 0.56–1.61 Å(모델당 4–20쌍, scrambled 최대 42), #129 0.61–1.33 Å(operator 5–11쌍), #270 1.26–2.48 Å(decoy 3/5에서 sub-2 Å), "
        "#25 1.79/1.83 Å. 코퍼스 최소값은 <b>0.32 Å(#281, 473 complex model 4)</b>이다. #170의 1.62 Å은 표에 있지만 원문이 충돌 이상치로 명명하지 않아 "
        "경계로 분류한다. 실무 규칙은 <code>has_clash=0.0</code>을 '충돌 없음'으로 쓰지 않고 최소 중원자 거리와 기준 미만 쌍 수를 병기하는 것이다. "
        "외부 clash rescoring은 모든 프리프린트에서 [미확인]이다.", "body"))
    st.extend(table_split("8", "AF3 has_clash=0.0 vs 최소 중원자 거리 — 명시 7편 + 경계 1편 (data/corpus_13_inventory.json)", T["hasclash"], note=T["hasclash_note"]))
    st.append(figure_block(3, "fig3_has_clash_paradox.png",
                           "has_clash=0.0과 최소 중원자 거리. (A) 명시 7편+경계 #170의 최소 거리와 2.0 Å 기준선(라벨은 has_clash=0.0 보고 모델 수), "
                           "(B) 12 AF3 편의 커버리지(명시 7·경계 1·미문서 4), (C) 보고된 2.0 Å 미만 원자쌍 수. 출처: data/derived_metrics.json.", width=CONTENT_W))

    st.extend(h2("3.5 식별자 생존, 재현 격차, 보고 감사"))
    st.append(P(
        f"<b>삭제 UniProt(F1).</b> 4편의 인용 UniProtKB accession {S['deleted_uniprot_total']}건이 Inactive/DELETED다: #170 4건"
        "(A0A7C5G353, D9PLQ0, A0A0Q9L7W7, A0A357KMR9), #269 1건(A0A1F6CQV8; UniParc UPI0008C55A8F, GenBank OGG51546.1), #270 1건"
        "(A0A1I2WKQ9; UniParc UPI0008EF530F, RefSeq WP_090445769.1), #145 3건(A0A7W1BZL2, A0A7G9Z1B8, A0A8B3S473; UniParc/AFDB 복구). "
        "각 편은 UniParc·GenBank/RefSeq·AFDB 모델로 서열을 복구했으며 이는 SOP 2단계가 요구하는 식별자 생존 확인 그 자체다(그림 5A, 표 9).", "body"))
    st.append(P(
        "오류로 단정할 수 없는 재현 격차도 흔했다: #170의 '87 tagged genes'는 strict 51 / loose 69로만 재현, #279는 세균 PF05049를 54건으로 세어 "
        "원문 67건과 다름, #269의 짝 σ는 원문 목록에 없어 GenBank에서 복구, #281은 원문 오류 2건(좌표·473 aa isoform)을 정정하고 공개 SRL_932.fasta "
        "키메라를 밝힘. 여러 편의 대규모 census 통계(#279 GTDB, #269 241 species/2,072 homologs, #270 94 relatives/66,725,340 AFDB chains, #306 195 groups, "
        "#145 metagenomic representatives, #282 33 fusions/68 loci 등)는 원본 목록 비공개로 [미확인]이다.", "body"))
    st.append(P(
        "보고·버전관리 감사(6단계): 13/13 패키지가 공통 파일 세트를 갖췄고, 12/13가 단일 <code>verified_numbers.json</code>을 사용(#281은 단계별 JSON), "
        "13/13이 ORCID 0009-0007-7658-6561을 기재, 13/13이 2026-12-28 12:13 KST 스냅샷에서 Publication/Preprint였다. 7편은 준비만 하고 제출하지 않은 "
        "AF3 입력을 갖고 있어 실행 job과 분리해 기록했다.", "body"))
    st.extend(table_split("9", "삭제(Inactive/DELETED) UniProt accession 9건 — 4편", T["deleted"],
                          note="제외: #145 UPI001F2585DF(Portibacter marinus, UniParc-only; RefSeq WP_235299765)는 삭제된 UniProtKB accession이 아니므로 별도 표기."))
    st.append(figure_block(5, "fig5_database_and_falsification.png",
                           "데이터베이스 레코드와 자기반증 원장. (A) 편별 삭제 UniProt 레코드(9건/4편), (B) 편별 자기반증 원장 항목(23건/11편; "
                           "진한 막대=가설 철회·하향 6편), (C) 철회 상태별 항목 분할(14건/6편 vs 9건/5편). 출처: data/derived_metrics.json.", width=CONTENT_W))

    st.extend(h2("3.6 실패 모드 종합과 프로토콜 드리프트"))
    st.extend(table_split("5", "13편 × 6대 실패 모드 매트릭스 (● 명시 / ◐ 부분·경계 / ○ 없음 / — 해당 없음)", T["matrix"], note=T["matrix_note"]))
    st.extend(table_split("6", "6대 실패 모드 택소노미와 코퍼스 사례 (생성 표)", T["taxonomy"]))
    st.append(P(
        f"13 × 6 매핑(표 5, 그림 2A)에서 <b>13편 중 12편이 최소 1개 실패 모드를 문서화</b>했다(예외 292-P2는 AF3 없음·문서 사례 없음). 유형별 문서화/부분은 "
        f"F1 {dm['taxonomy_counts'][0]['n_documented']}/{dm['taxonomy_counts'][0]['n_partial']}, F2 {dm['taxonomy_counts'][1]['n_documented']}/{dm['taxonomy_counts'][1]['n_partial']}, "
        f"F3 {dm['taxonomy_counts'][2]['n_documented']}/{dm['taxonomy_counts'][2]['n_partial']}, F4 {dm['taxonomy_counts'][3]['n_documented']}/{dm['taxonomy_counts'][3]['n_partial']}, "
        f"F5 {dm['taxonomy_counts'][4]['n_documented']}/{dm['taxonomy_counts'][4]['n_partial']}, F6 {dm['taxonomy_counts'][5]['n_documented']}/{dm['taxonomy_counts'][5]['n_partial']}이다. "
        "<b>프로토콜 드리프트</b>는 공개 순서에서 보인다(그림 2C): 초기 template-ON 4편(292-P1·292-P3·#281·#25)은 템플릿 감사 기록이 없고, template-free 재실행은 "
        "#279·#270부터 시작되며, 출력 mmCIF 체인 명시검증은 #145 오배정 이후 #129·#282에서 문서화됐다. 이는 개별 논문의 실패라기보다 사흘 코퍼스 기간에 "
        "프로토콜이 성숙한 증거이며, 초기 프리프린트의 소급 감사를 정당화한다.", "body"))
    st.append(figure_block(2, "fig2_failure_mode_matrix.png",
                           "실패 모드 매트릭스와 프로토콜 드리프트. (A) 13편 × 6대 실패 모드(● 문서화, ◐ 부분·경계, ○ 미문서, — 해당 없음/AF3 없음), "
                           "(B) 유형별 편 수, (C) 공개 순서에 따른 프로토콜 드리프트(템플릿 감사 문서화·체인 검증 문서화). 출처: data/derived_metrics.json.", width=CONTENT_W))

    # ================= Ⅳ. 고찰 =================
    st.extend(h1("Ⅳ", "고찰"))
    st.extend(h2("4.1 부정적 결과를 기록하는 일은 부록이 아니라 프로토콜의 일부다"))
    st.append(P(
        "이 코퍼스의 가장 두드러진 특징은 실패한 기대의 수가 아니라 실패를 기록했다는 점이다: 13편 중 11편의 자기반증 항목 23건, 그중 6편이 결론에서 "
        "가설을 철회·하향했다. 긍정적 주장을 보상하는 연구 문화에서 부정적 결과는 보통 '지지되지 않음'으로 처리되고 묻힌다. 여기서는 부정적 결과가 "
        "핵심이다. 철회된 주장은 다음 감사자에게 어떤 검정이 결정적이었는지 알려준다. #25의 소수성 일치 셔플은 서열 특이성 주장을 철회한 이유이고, "
        "#170의 51.6–71.0% 포켓 겹침은 포켓 위치 특이성을 더 이상 주장하지 않는 이유이며, #145의 chain 정정은 이전에 보고한 RNA-pair 반전 문장을 "
        "삭제한 이유다. 철회·정정을 원장(표 7)으로 남기면 사적인 부끄러움이 아니라 재사용 가능한 증거가 되고, SOP 5단계 게이트가 그 위에서 작동하게 된다.", "body"))
    st.extend(h2("4.2 6대 실패 모드의 일반화"))
    st.append(P(
        "6대 실패 모드는 AI 생성 구조·유전체 가설을 가설을 낳게 한 도구로 평가하는 모든 곳에서 반복될 가능성이 높다. (i) <b>식별자 소실</b>은 시간과 "
        "데이터베이스 개정에 따라 커지므로 구조 모델링 전에 Inactive/DELETED 여부를 확인해야 한다. (ii) <b>템플릿 순환성</b>은 AFDB 템플릿이 같은 "
        "패밀리에서 온 모델에 내재하므로, fold 유사성 주장을 독립 지지로 세기 전에 template-free 재실행을 의무화해야 한다. (iii) <b>체인 오배정</b>은 "
        "출력 mmCIF 서열·토큰 수에 대한 한 줄 assertion으로 없앨 수 있는 소프트웨어 수준 착시다. (iv) <b>셔플에도 유지되는 표면 기하</b>는 셔플 "
        "대조의 ipTM이 낮다는 사실만으로 서열 특이성을 주장할 수 없음을 보여준다. 대조가 같은 포켓에 앉는지, 촉매 기하를 재현하는지 물어야 한다. "
        "(v) <b>has_clash=0.0 역설</b>은 요약 플래그가 물리적 타당성 검정이 아님을 상기시킨다; 최소 중원자 거리와 기준 미만 쌍 수가 모든 AF3 보고에 "
        "들어가야 한다. (vi) <b>자기반증</b>은 다른 다섯 유형을 잡아내는 메타 실패 모드다. 자기반증이 없는 코퍼스는 칭찬이 아니라 의심의 대상이어야 한다. "
        "이 범주는 서술적이며 모든 AF3 연구가 여섯 유형을 모두 겪는다는 주장이 아니다.", "body"))
    st.extend(h2("4.3 프로토콜 드리프트와 소급 재감사"))
    st.append(P(
        "초기 template-ON 4편(292-P1·292-P3·#281·#25)은 템플릿 적중 기록이 없고, 체인 명시검증은 #145 오배정 이후에야 문서화됐다. 이 드리프트는 감사 "
        "프로토콜이 노출을 통해 개선되며 완성된 형태로 나타나지 않음을 시사한다. 실무적 대응은 두 가지다: 감사 보고는 사용한 프로토콜 버전을 기록해야 하고, "
        "오래된 프리프린트는 새로 추가된 단계(템플릿 적중 확인, 체인 assertion, sub-2.0 Å 스캔)의 저비용 소급 감사를 예약해야 한다. 자기 프로토콜 "
        "드리프트를 투명하게 밝히는 코퍼스가 모든 프리프린트가 처음부터 같은 SOP를 따랐다고 제시하는 코퍼스보다 고치기 쉽다.", "body"))
    st.extend(h2("4.4 한계와 정직한 자기감사 — 초기 4편 프로토콜 드리프트 포함"))
    st.append(P(
        "<b>(1) 단일 감사자·동일 파이프라인.</b> 감사된 13편은 모두 한 1인 분석 파이프라인에서 나왔고 단일 저자가 재분석했다. 무작위 표본이 아니며 저자 "
        "자신의 관례를 과대표집할 수 있다. <b>(2) 습식 증거 없음.</b> 모든 가설과 감사 결론은 컴퓨테이션 기반이고 동료심사 전이며, AF3 음성은 결합·촉매 "
        "활성의 부재를 증명하지 않는다. <b>(3) 단일 seed.</b> job당 5모델은 독립 반복이 아니고 모든 범위는 서술적이다. <b>(4) 미확인 통계·선행감사 범위.</b> "
        "대규모 census 수치는 [미확인]이고, '0건' 문구는 2026-12-27~28 검색 공개 인덱스 범위 한정이며 X는 미검색이다; 우선권 주장이 아니다. "
        "<b>(5) 프로토콜 드리프트·누락 기록.</b> 초기 template-ON 4편은 템플릿 감사 기록이 없고, 출력 mmCIF 체인 명시검증은 3편만 문서화됐으며, 외부 clash "
        "rescoring은 수행되지 않았다. 이는 감사 미보고·[미확인]으로 남긴다. <b>(6) 스냅샷.</b> 계수는 "
        f"{SNAP} 스냅샷에 고정됐으며, 이후 13개 저장소가 바뀌면 원장을 재생성해야 한다. <b>(7) 택소노미의 큐레이션.</b> 13×6 매트릭스는 문서화된 본문에서 "
        "조립했고 경계 사례의 코딩은 큐레이터에 따라 달라질 수 있다. 이를 완화하려고 명시와 경계를 분리하고, 원장·파생 지표를 CSV/JSON으로 공개하고, 모든 표·그림을 "
        "그 파일에서 생성했다. <b>(8) 일반화 한계.</b> 6대 유형은 이 13편에서 도출한 출발점 체크리스트이지 AI 보조 생물학 오류의 완전한 온톨로지가 아니다.", "body"))
    st.extend(h2("4.5 편집자·심사자·플랫폼을 위한 체크리스트"))
    st.append(P(
        "구조예측에 의존하는 conjecture·프리프린트에는 여섯 질문을 권한다. (1) 범위 한정 선행감사 검색을 수행·기록했는가? (2) 모든 원문 수치를 공개 "
        "레코드에서 재계산할 수 있고 인용 accession은 살아 있거나 UniParc/GenBank로 복구했는가? (3) 템플릿이 주장 fold의 상동체인지 확인했고, 그렇다면 "
        "template-free 재실행을 했는가? (4) 입력 순서를 가정하지 않고 출력 mmCIF에서 chain 동일성을 확인했는가? (5) 조성/소수성 일치 음성 대조를 실행했고 "
        "같은 포켓·표면에 앉았는지 확인했으며, has_clash=0.0만이 아니라 최소 중원자 거리를 보고했는가? (6) changelog에 정정을 기록하고 결론에서 생존한 "
        "주장과 철회한 주장을 구분했는가? 어느 하나가 '아니오'라고 해서 즉시 거절 사유는 아니지만 독자에게 보여야 한다.", "body"))

    # ================= Ⅴ. 결론 =================
    st.extend(h1("Ⅴ", "결론"))
    st.append(P(
        "11개 Claude Conjecture를 다룬 13편 프리프린트에서 6단계 감사 SOP, 6대 실패 모드 택소노미, 재현 가능한 정량 코퍼스 기록을 추출했다: "
        "프리프린트 13편, Conjecture 11개, AF3 43 jobs·215 models(고유 42 jobs·210 models), 4편의 삭제 UniProt 9건, 순환 템플릿 4편과 "
        "template-informed 대조 3편, chain 오배정 정정 1편, 셔플 대조 8편(7편 표면·포켓 유지), has_clash 모순 명시 7편+경계 1편, "
        "자기반증 원장 23건/11편(가설 철회·하향 6편). 재사용 가능한 것은 특정 판정이 아니라 프로토콜과 원장이다. 모든 판단은 공개 기록, 버전 파일, "
        "명시된 게이트에 묶여 있다. 코퍼스는 작고 단일 감사자·전적으로 컴퓨테이션 기반이므로, 실험적 증명이나 우선권 주장이 아니라 공유 감사 실무의 "
        "출발점으로 제시한다.", "body"))

    st.extend(h1("Ⅵ", "데이터·코드 가용성"))
    st.append(P(
        "전체 패키지는 <code>publish/ai-conjecture-audit-methodology/</code>(Version 1.0.0, 2026-12-28)에 있다. "
        "<code>data/corpus_13_inventory.{csv,json}</code>, <code>data/aggregate_stats.json</code>, <code>data/derived_metrics.json</code>, "
        "<code>data/appendix_queue.json</code>, <code>tables/</code>(자동 생성 CSV·Markdown), <code>figures/</code>(300 dpi PNG+PDF 5장), "
        "<code>scripts/</code>(데이터 준비·파생 지표·표·그림·원고·PDF·QA), <code>MANUSCRIPT.md</code>, <code>MANUSCRIPT_KO.pdf</code>, "
        "<code>README.md</code>, <code>CITATION.cff</code>, <code>NOTICE.md</code>, <code>LICENSE</code>, <code>LICENSE-DATA</code>, "
        "<code>QA_CHECKLIST.md</code>, <code>sha256_manifest.txt</code>를 포함한다. 모든 코퍼스 수치는 13편 프리프린트[1]–[13]와 그 공개 DOI로 "
        "추적되며 원시 AF3 좌표·PAE 행렬은 재배포하지 않는다. 코드·문서·표·그림은 CC BY 4.0(<code>LICENSE</code>), 파생 데이터 기록은 "
        "CC BY 4.0(<code>LICENSE-DATA</code>)이다.", "body"))
    st.extend(h1("Ⅶ", "저자 기여 · 이해상충 · 연구비"))
    st.append(P("<b>저자 기여:</b> 단독 저자 — 연구 설계, 코퍼스 큐레이션, 분석, 그림, 원고. <b>이해상충:</b> 없음. <b>연구비:</b> 없음.", "body"))

    # ================= References =================
    st.extend(h1("Ⅷ", "참고문헌"))
    for p in inv["papers"]:
        st.append(Paragraph(
            f"[{p['seq']}]  Gilboda, Ph.D. (2026). <i>{esc(p['title'])}</i>. Version {p['version']}, released {p['date_released']}. "
            f"Zenodo preprint. <b>Version DOI:</b> {p['version_doi']}; <b>Concept DOI:</b> {p['concept_doi']}. "
            f"저장소: {p['repo_url']} (paper <code>{p['paper_id']}</code>; Conjecture #{p['conjecture']}).", S_["ref"]))
    st.append(Spacer(1, 3))
    others = [
        "Abramson, J. et al. Accurate structure prediction of biomolecular interactions with AlphaFold 3. <i>Nature</i> <b>630</b>, 493–500 (2024).",
        "Anthropic. <i>Claude Conjectures</i> platform. <font color='#2C4360'>https://conjectures.claude.com/</font> (플랫폼 스냅샷 2026-12-28 KST 조회).",
        "Rodrigues. Prior structural audit of Claude Conjecture #292. Zenodo (2026-12-23). doi:10.5281/zenodo.25575661 (#292 3부작에 인용).",
        "Google DeepMind / Isomorphic Labs. <i>AlphaFold Server Output Terms of Use</i>. <font color='#2C4360'>https://alphafoldserver.com/output-terms</font> (2026-12-28 조회).",
        "UniProt Consortium. UniProtKB / UniParc database records. <font color='#2C4360'>https://www.uniprot.org/</font> (2026-12-27~28 조회); NCBI GenBank/RefSeq; AlphaFold DB v6; RCSB PDB; Pfam.",
    ]
    for i, r in enumerate(others, 14):
        st.append(Paragraph(f"[{i}]  {r}", S_["ref"]))
    st.append(Spacer(1, 8))

    # ================= Appendix A =================
    st.append(PageBreak())
    st.extend(h1("부록 A", "향후 확장 대기열 — v1.1 후보 6건 (모든 코퍼스 합계에서 제외)"))
    st.append(P(
        "아래 6건은 프리프린트 DOI가 없으며 이 논문의 어떤 코퍼스 합계·표·그림에도 포함되지 않는다(13편 / 11 Conjecture / 43 jobs·215 models; 삭제 UniProt 9건; "
        "has_clash 명시 7+경계 1; 셔플 8편; 가설 철회 6편). 원 기획안의 게이트(AF3 완료, Phase 1 재현, 공개 패키지·DOI, 원장 스키마 적합, 택소노미 비변경)를 "
        "모두 충족하면 v1.1에서 편입한다.", "body"))
    st.extend(table_split("A1", "향후 확장 대기열 6후보 (스냅샷 " + SNAP + ")", T["queue"]))

    # ================= Appendix B =================
    st.append(PageBreak())
    st.extend(h1("부록 B", "13편 전수 요약표 — 핵심 결론·한계·자기반증"))
    st.append(P("아래 표는 <code>data/corpus_13_inventory.json</code>의 각 레코드 원문을 그대로 읽어 코드로 생성한 전수 요약표다.", "small"))
    st.extend(table_split("B1", "13편 핵심 결론 (key_conclusion_ko)", T["B1"]))
    st.extend(table_split("B2", "13편 정직한 한계·자기반증 (honest_limitations_ko / self_falsification)", T["B2"]))

    # ================= Appendix C =================
    st.extend(h1("부록 C", "용어"))
    gloss = [
        ["용어", "정의"],
        ["코퍼스 단위", "Concept DOI 1개 = 프리프린트 1편. #292는 3편으로 센다(Concept DOI 3·Version DOI 3, Conjecture ID는 1)."],
        ["AF3 job / model", "실행 완료된 AlphaFold Server job / job당 5모델. 합계 43 jobs·215 models, 고유 42·210(292-P3 WT 5 = 292-P1 J1 재사용)."],
        ["template-free", "모든 job이 <code>useStructureTemplate: false</code>=<code>yes_full</code>, 일부=<code>partial</code>, 전부 ON=<code>no</code>, AF3 없음=<code>n/a</code>."],
        ["템플릿 순환성", "AFDB/AF3 템플릿이 주장 fold의 상동체여서 유사성이 순환. 순환 적발 4편(#279·#270·#129·#282), 비순환 대조 1편(#145), template-informed 3편(#170·#269·#306)."],
        ["template-informed", "양성 대조 펩타이드만 템플릿에 맞고 시험 서열은 다른 경우(비대칭). de novo 증거로 세지 않는다."],
        ["체인 명시검증", "출력 mmCIF <code>label_asym_id</code>·서열·원자/token 수로 chain을 assert. 오배정 정정 1(#145), 문서화 3(#145·#129·#282)."],
        ["셔플 음성 대조", "조성 일치 셔플(#25·#306·#170·#269·#270·#145·#129), 소수성 일치 block 셔플(#25 #2), reversed-spacer guide(#282)."],
        ["has_clash 명시 / 경계", "원문이 <code>has_clash=0.0</code>과 <2.0 Å 중원자 접촉의 공존을 명시=<code>explicit</code>(7편); 표에만 있고 충돌로 미명명=<code>borderline</code>(#170 1.62 Å)."],
        ["삭제 UniProt", "프리프린트가 UniProtKB <code>Inactive/DELETED</code>로 명시한 accession 9건/4편(#170 4, #269 1, #270 1, #145 3)."],
        ["자기반증 원장", "프리프린트 스스로 철회·하향·기각·정정한 항목(23건/11편). 그중 가설을 명시적으로 철회·하향한 편 6편."],
        ["프로토콜 드리프트", "초기 4편 template-ON은 템플릿 감사 기록 없음, 체인 명시검증은 #145 오배정 이후 #129·#282에서 문서화 — SOP가 기간 중 성숙."],
        ["[미확인]", "공개 자료가 없어 재현하지 못한 원문 통계·검색 범위. 대체값을 넣지 않는다."],
    ]
    st.append(make_table(gloss, [88, 415], font_size=6.4, leading=8.7))
    st.append(Spacer(1, 6))
    st.append(P(
        f"<b>문서 최종 업데이트: {BUILT}.</b> 본 보고서의 모든 수치는 {SNAP} 스냅샷의 13편 프리프린트 원장·집계(2026-12-28 12:23 KST)와 "
        "AlphaFold 3 관련 공개 서술에 한정된다. 새 AF3 작업은 수행하지 않았고, 감사된 프리프린트의 원시 AF3 출력은 재배포하지 않는다. "
        "컴퓨테이션 프리프린트(동료심사 전)이며 의료·임상 조언이 아니다.", "note"))
    return st


def main():
    story = build_story()
    doc = PaperDoc(str(OUT_PDF))
    doc.multiBuild(story)
    import fitz
    d = fitz.open(OUT_PDF)
    n = d.page_count
    d.close()
    print("built", OUT_PDF, os.path.getsize(OUT_PDF), "bytes, pages", n, "updated", BUILT)


if __name__ == "__main__":
    main()
