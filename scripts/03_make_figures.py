#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03_make_figures.py — generate Figures 1-5 (300 dpi PNG + vector PDF) from data/ only.

Reads: data/derived_metrics.json, data/aggregate_stats.json, data/build_meta.json
Writes: figures/fig1_pipeline_and_corpus.{png,pdf}
        figures/fig2_failure_mode_matrix.{png,pdf}
        figures/fig3_has_clash_paradox.{png,pdf}
        figures/fig4_template_and_shuffle.{png,pdf}
        figures/fig5_database_and_falsification.{png,pdf}
        figures/figure_manifest.json
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
DATA = PKG / "data"
FIG = PKG / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = "#1B2A41"
NAVY_SOFT = "#2C4360"
SLATE = "#54657A"
MUTED = "#6B7A8C"
LIGHT = "#C9D2DC"
PANEL = "#F4F7FA"
GOLD = "#C8A45C"
GOLD_DARK = "#8A6A2C"
GREEN = "#2B6654"
TEAL = "#1F6F8B"
TERRA = "#B05A3C"
TERRA_DARK = "#8D452C"
RED = "#8E4139"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.6,
    "axes.edgecolor": SLATE,
    "axes.labelcolor": NAVY,
    "axes.titlecolor": NAVY,
    "axes.titlesize": 9.8,
    "axes.titleweight": "bold",
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.unicode_minus": False,
})


def load() -> tuple[dict, dict, dict]:
    dm = json.loads((DATA / "derived_metrics.json").read_text(encoding="utf-8"))
    agg = json.loads((DATA / "aggregate_stats.json").read_text(encoding="utf-8"))
    meta = json.loads((DATA / "build_meta.json").read_text(encoding="utf-8"))
    return dm, agg, meta


def save(fig, stem: str, meta: dict) -> None:
    png = FIG / f"{stem}.png"
    pdf = FIG / f"{stem}.pdf"
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        fig.savefig(png, dpi=300, bbox_inches="tight", pad_inches=0.12)
        fig.savefig(pdf, bbox_inches="tight", pad_inches=0.12)
        glyph = [str(x.message) for x in w if "Glyph" in str(x.message)]
    if glyph:
        raise RuntimeError(f"missing glyph in {stem}: {glyph[:2]}")
    plt.close(fig)
    print("wrote", png.name, pdf.name)


def panel_tag(ax, letter: str, title: str, x: float = 0.0, y: float = 1.045) -> None:
    ax.text(x, y, f"{letter}  ", transform=ax.transAxes, fontsize=12, fontweight="bold",
            color=NAVY, va="bottom", ha="left")
    ax.text(x + 0.045, y + 0.004, title, transform=ax.transAxes, fontsize=9.8, fontweight="bold",
            color=NAVY, va="bottom", ha="left")


TEMPLATE_COL = {
    "yes_full": GREEN,
    "partial": TEAL,
    "no": NAVY_SOFT,
    "n/a": LIGHT,
}
TEMPLATE_LAB = {
    "yes_full": "template-free (full)",
    "partial": "template-free (partial, 1/3 job)",
    "no": "template ON only",
    "n/a": "no AF3 (#292-P2)",
}


# ============================================================================
# Figure 1 — 6-step audit SOP plus corpus timeline and scale
# ============================================================================
def figure1(dm: dict, agg: dict, meta: dict) -> None:
    S = dm["summary"]
    papers = dm["papers"]
    fig = plt.figure(figsize=(13.6, 9.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.08, 1.0], hspace=0.28, wspace=0.16,
                          left=0.045, right=0.985, top=0.935, bottom=0.065)

    # ---------- Panel A: SOP flowchart ----------
    axA = fig.add_subplot(gs[0, :])
    axA.set_xlim(0, 1); axA.set_ylim(0, 1); axA.axis("off")
    axA.text(0.0, 1.035, "A", transform=axA.transAxes, fontsize=12, fontweight="bold", color=NAVY, va="bottom")
    axA.text(0.018, 1.039, "Six-step audit protocol (SOP) and stop/re-run gates", transform=axA.transAxes,
             fontsize=10.4, fontweight="bold", color=NAVY, va="bottom")
    box_specs = [
        ("1", "Scoped prior-audit ledger",
         "Search public indexes; record scope, time, queries",
         "Gate: prior audit ≥1 → claim difference only"),
        ("2", "Primary-record reproduction\n& identifier survival",
         "Recompute original numbers; check UniProt\nInactive/DELETED and recover via UniParc",
         "Gate: unrecoverable → conditional or [unverified]"),
        ("3", "Template circularity audit",
         "Audit AFDB/AF3 templates; template-free re-run\nwhen the template is a fold homologue",
         "Gate: circular → no fold claim without free run"),
        ("4", "Chain identity from output mmCIF",
         "Assert label_asym_id, sequence, atom/token\ncounts for every model; note offsets",
         "Gate: mismatch → halt and discard numbers"),
        ("5", "Shuffle + template-free\nself-falsification",
         "Composition/hydropathy shuffle; pocket overlap;\nscan heavy-atom contacts <2.0 Å",
         "Gate: same pocket/geometry → withdraw claim"),
        ("6", "Disclosure & version control",
         "NOT-claimed list; [unverified] ledger;\nVersion DOI + Concept DOI + changelog; QA",
         "Gate: QA failure → block release / DOI"),
    ]
    bw, bh = 0.305, 0.395
    xs = [0.012, 0.3475, 0.683]
    ys = [0.555, 0.055]
    centers = []
    for i, (num, title, body, gate) in enumerate(box_specs):
        row, col = divmod(i, 3)
        x, y = xs[col], ys[row]
        centers.append((x + bw / 2, y + bh / 2))
        box = FancyBboxPatch((x, y), bw, bh, boxstyle="round,pad=0.006,rounding_size=0.012",
                             linewidth=0.9, edgecolor="#C9D2DC", facecolor="#F7F9FC")
        axA.add_patch(box)
        bar = Rectangle((x, y), 0.017, bh, facecolor=NAVY, edgecolor="none")
        axA.add_patch(bar)
        axA.text(x + 0.032, y + bh - 0.075, f"STEP {num}", fontsize=7.4, fontweight="bold", color=GOLD_DARK, va="center")
        axA.text(x + 0.032, y + bh - 0.175, title, fontsize=9.0, fontweight="bold", color=NAVY, va="center", linespacing=1.15)
        axA.text(x + 0.032, y + bh - 0.295, body, fontsize=6.9, color=NAVY_SOFT, va="center", linespacing=1.25)
        axA.text(x + 0.032, y + 0.045, gate, fontsize=6.7, color=TERRA_DARK, fontweight="bold", va="center")
        # gate chip marker
        axA.add_patch(FancyBboxPatch((x + 0.018, y + 0.022), 0.009, 0.065, boxstyle="round,pad=0.002,rounding_size=0.003",
                                     facecolor=GOLD, edgecolor="none"))
    # arrows inside rows
    for row in (0, 1):
        for col in (0, 1):
            x0 = xs[col] + bw + 0.002
            y0 = ys[row] + bh / 2
            axA.add_patch(FancyArrowPatch((x0, y0), (x0 + 0.027, y0), arrowstyle="-|>", mutation_scale=11,
                                          linewidth=1.4, color=SLATE))
    # snake arrow from box 3 (top right) to box 4 (bottom left)
    start = (xs[2] + bw * 0.5, ys[0] - 0.006)
    mid = (xs[2] + bw * 0.5, 0.505)
    mid2 = (xs[0] + bw * 0.5, 0.505)
    end = (xs[0] + bw * 0.5, ys[1] + bh + 0.006)
    axA.plot([start[0], mid[0]], [start[1], mid[1]], color=SLATE, lw=1.3, ls=(0, (4, 2)))
    axA.plot([mid2[0], mid[0]], [mid2[1], mid[1]], color=SLATE, lw=1.3, ls=(0, (4, 2)))
    axA.add_patch(FancyArrowPatch((mid2[0], mid2[1]), end, arrowstyle="-|>", mutation_scale=11,
                                  linewidth=1.4, color=SLATE))
    axA.text(0.5, 0.512, "after each gate passes", fontsize=6.6, color=MUTED, ha="center", va="bottom",
             bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none"))

    # ---------- Panel B: timeline ----------
    axB = fig.add_subplot(gs[1, 0])
    dates = ["2026-12-26", "2026-12-27", "2026-12-28"]
    xmap = {d: i for i, d in enumerate(dates)}
    rng = np.random.default_rng(7)
    # offsets within a date column by order of appearance to avoid overlap
    for d in dates:
        grp = [p for p in papers if p["date_released"] == d]
        n = len(grp)
        for k, p in enumerate(grp):
            x = xmap[d] + (k - (n - 1) / 2) * 0.11
            models = p["af3_models"]
            if models == 0:
                axB.scatter([x], [p["seq"]], s=42, marker="x", color=TERRA_DARK, linewidths=1.5, zorder=3)
            else:
                axB.scatter([x], [p["seq"]], s=22 + models * 5.2, color=TEMPLATE_COL[p["template_free"]],
                            edgecolor="white", linewidth=0.8, zorder=3)
            axB.text(x + 0.065, p["seq"], f"{p['paper_id']}", fontsize=7.3, color=NAVY, va="center", ha="left")
    axB.set_xticks(range(3))
    axB.set_xticklabels([f"{d}\n({sum(p['date_released'] == d for p in papers)} preprints)" for d in dates], fontsize=7.8)
    axB.set_xlim(-0.55, 2.95)
    axB.set_ylim(0.3, 13.9)
    axB.set_yticks(range(1, 14))
    axB.set_yticklabels([str(i) for i in range(1, 14)], fontsize=6.5)
    axB.set_ylabel("corpus row (release order)", fontsize=8.0)
    axB.set_xlabel("release date (KST)", fontsize=8.0)
    axB.grid(axis="y", alpha=0.16)
    panel_tag(axB, "B", "Timeline (13 preprints / 11 Conjectures). Bubble area = AF3 models (× marks 0)", y=1.035)
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=GREEN, markeredgecolor="white", markersize=8, label="template-free (full)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=TEAL, markeredgecolor="white", markersize=8, label="template-free (partial)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=NAVY_SOFT, markeredgecolor="white", markersize=8, label="template ON only"),
        Line2D([0], [0], marker="x", color=TERRA_DARK, linestyle="none", markersize=7, label="no AF3"),
    ]
    axB.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.005, 0.985), fontsize=6.5, frameon=True,
               facecolor="white", edgecolor="none", framealpha=0.92, ncol=2, handletextpad=0.3,
               columnspacing=0.9, borderaxespad=0.3)

    # ---------- Panel C: scale per paper ----------
    axC = fig.add_subplot(gs[1, 1])
    y = np.arange(len(papers))
    models = [p["af3_models"] for p in papers]
    jobs = [p["af3_jobs"] for p in papers]
    colors = [TEMPLATE_COL[p["template_free"]] for p in papers]
    axC.barh(y, models, color=colors, edgecolor="white", linewidth=0.6, height=0.72)
    axC.set_yticks(y)
    axC.set_yticklabels([p["paper_id"] for p in papers], fontsize=7.4)
    axC.invert_yaxis()
    axC.set_xlim(0, 36)
    axC.set_xlabel("AF3 models (5 per job)", fontsize=8.0)
    for i, (j, m) in enumerate(zip(jobs, models)):
        axC.text(m + 0.6, i, f"{j}j / {m}m" if m else "0j / 0m", va="center", fontsize=6.6, color=SLATE)
    axC.grid(axis="x", alpha=0.16)
    axC.axvline(25, color=LIGHT, lw=0.8, ls=":")
    panel_tag(axC, "C", f"AF3 scale: {S['af3_jobs_sum']} jobs / {S['af3_models_sum']} models "
                        f"(unique {S['af3_jobs_unique']} / {S['af3_models_unique']})", y=1.035)
    axC.text(0.985, 0.03, "12/13 preprints use AF3\n292-P2: no AF3",
             transform=axC.transAxes, ha="right", va="bottom", fontsize=6.8, color=MUTED)

    save(fig, "fig1_pipeline_and_corpus", meta)


# ============================================================================
# Figure 2 — 13 x 6 failure-mode matrix, counts, protocol drift
# ============================================================================
def figure2(dm: dict, agg: dict, meta: dict) -> None:
    papers = dm["papers"]
    tc = dm["taxonomy_counts"]
    fig = plt.figure(figsize=(13.8, 8.8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.28, 1.0], height_ratios=[1.0, 1.0],
                          hspace=0.42, wspace=0.22, left=0.06, right=0.985, top=0.925, bottom=0.085)
    axA = fig.add_subplot(gs[:, 0])
    axB = fig.add_subplot(gs[0, 1])
    axC = fig.add_subplot(gs[1, 1])

    # ---------- Panel A: matrix ----------
    nrows, ncols = len(papers), 6
    short_names = ["ID / repro", "Template", "Chain", "Shuffle", "has_clash", "Self-falsify"]
    col_labels = []
    for t, sn in zip(tc, short_names):
        head = f"{t['code']}  {t['n_documented']}✓" + (f" +{t['n_partial']}◐" if t["n_partial"] else "")
        col_labels.append(head + "\n" + sn)
    axA.set_xlim(-0.5, ncols - 0.5); axA.set_ylim(nrows - 0.5, -0.5)
    cell_col = {2: NAVY, 1: GOLD, 0: "#E8EDF3", -1: "#F7F8FA"}
    glyph = {2: "●", 1: "◐", 0: "○", -1: "—"}
    glyph_col = {2: "white", 1: NAVY, 0: SLATE, -1: LIGHT}
    for i, p in enumerate(papers):
        for j, c in enumerate(p["taxonomy"]):
            axA.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=cell_col[c], edgecolor="white", linewidth=1.2))
            axA.text(j, i, glyph[c], ha="center", va="center", fontsize=11.5, color=glyph_col[c])
    axA.set_xticks(range(ncols))
    axA.set_xticklabels(col_labels, fontsize=7.5)
    axA.xaxis.tick_top()
    axA.tick_params(axis="x", length=0, pad=4)
    axA.set_yticks(range(nrows))
    axA.set_yticklabels([p["paper_id"] for p in papers], fontsize=7.8)
    axA.tick_params(axis="y", length=0, pad=4)
    axA.set_xticks(np.arange(-0.5, ncols, 1), minor=True)
    axA.set_yticks(np.arange(-0.5, nrows, 1), minor=True)
    axA.grid(which="minor", color="white", linewidth=1.0)
    axA.tick_params(which="minor", length=0)
    for s in axA.spines.values():
        s.set_visible(False)
    panel_tag(axA, "A", "Failure-mode matrix: 13 preprints × 6 failure modes (documented / partial / absent / n/a)", y=1.085)
    leg = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=NAVY, markersize=8, label="● documented (✓)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=GOLD, markersize=8, label="◐ partial / borderline (△)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#E8EDF3", markeredgecolor=SLATE, markersize=8, label="○ not documented"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#F7F8FA", markeredgecolor=LIGHT, markersize=8, label="— not applicable / no AF3"),
    ]
    axA.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, -0.035), ncol=2, fontsize=7.0, frameon=False,
               handletextpad=0.4, columnspacing=1.2)

    # ---------- Panel B: counts per mode ----------
    codes = [t["code"] for t in tc][::-1]
    doc = np.array([t["n_documented"] for t in tc])[::-1]
    par = np.array([t["n_partial"] for t in tc])[::-1]
    y = np.arange(len(tc))
    axB.barh(y, doc, color=NAVY, height=0.62, label="documented")
    axB.barh(y, par, left=doc, color=GOLD, height=0.62, label="partial / borderline")
    for i in range(len(tc)):
        axB.text(doc[i] + par[i] + 0.15, i, f"{doc[i]}" + (f" (+{par[i]})" if par[i] else ""),
                 va="center", fontsize=7.6, color=NAVY, fontweight="bold")
    axB.set_yticks(y); axB.set_yticklabels(codes, fontsize=8.2)
    axB.set_xlim(0, 13.6)
    axB.set_xlabel("number of preprints (of 13; 292-P2 is n/a in every row)", fontsize=7.9)
    axB.grid(axis="x", alpha=0.16)
    axB.legend(loc="lower right", fontsize=6.8, frameon=False)
    panel_tag(axB, "B", "Preprints per failure mode", y=1.05)

    # ---------- Panel C: protocol drift ----------
    drift = dm["protocol_drift"]
    seq = [d["seq"] for d in drift]
    tpl = [d["template_audit_level"] for d in drift]
    chn = [d["chain_verification_level"] for d in drift]
    axC.axvspan(0.4, 5.6, color="#FAF3E3", zorder=0)
    axC.text(3.0, 1.42, "initial 4 preprints:\ntemplate audit not reported", ha="center", va="center",
             fontsize=6.7, color=GOLD_DARK)
    marker_style = {2: dict(marker="o", facecolor=NAVY, edgecolor="white", s=70),
                    1: dict(marker="o", facecolor=GOLD, edgecolor="white", s=70),
                    0: dict(marker="o", facecolor="white", edgecolor=SLATE, linewidth=1.2, s=55),
                    -1: dict(marker="_", color=LIGHT, s=120, linewidth=1.5)}
    for lane_y, vals in [(1.0, tpl), (0.35, chn)]:
        axC.plot([min(seq), max(seq)], [lane_y, lane_y], color=LIGHT, lw=0.8, zorder=1)
        for s, v in zip(seq, vals):
            axC.scatter([s], [lane_y], zorder=3, **marker_style[v])
    axC.set_yticks([1.0, 0.35])
    axC.set_yticklabels(["Template audit", "Chain identity"], fontsize=8.0)
    axC.set_ylim(0.0, 1.75)
    axC.set_xlim(0.4, 13.6)
    axC.set_xticks(seq)
    axC.set_xticklabels([d["paper_id"] for d in drift], rotation=45, ha="right", fontsize=7.0)
    axC.set_xlabel("preprints in release order (seq 1 → 13)", fontsize=7.9)
    axC.grid(axis="x", alpha=0.14)
    panel_tag(axC, "C", "Protocol drift: late stabilization of F2/F3 steps", y=1.06)
    hdrift = [Line2D([0], [0], marker="o", color="none", markerfacecolor=NAVY, markersize=6, label="documented"),
              Line2D([0], [0], marker="o", color="none", markerfacecolor=GOLD, markersize=6, label="partial"),
              Line2D([0], [0], marker="o", color="none", markerfacecolor="white", markeredgecolor=SLATE, markersize=6, label="not documented")]
    axC.legend(handles=hdrift, loc="lower right", fontsize=6.2, frameon=False, ncol=3, handletextpad=0.2,
               columnspacing=0.7, borderaxespad=0.2)

    save(fig, "fig2_failure_mode_matrix", meta)


# ============================================================================
# Figure 3 — has_clash = 0.0 vs minimum heavy-atom distance
# ============================================================================
HAS_CLASH_MODELS = {
    "281": "0.0 in 5/5 jobs (25 models)",
    "145": "0.0 in 10/10 models",
    "269": "0.0 in 5/5 models",
    "282": "0.0 in 15/15 models",
    "129": "0.0 in 15/15 models",
    "270": "0.0 in 5/5 models",
    "170": "0.0 in 10/10 models",
    "25": "0.0 in 25/25 models",
}


def figure3(dm: dict, agg: dict, meta: dict) -> None:
    papers = dm["papers"]
    S = dm["summary"]
    fig = plt.figure(figsize=(13.8, 7.9))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.28, 1.0], height_ratios=[1.0, 0.95],
                          hspace=0.42, wspace=0.18, left=0.075, right=0.985, top=0.91, bottom=0.145)
    axA = fig.add_subplot(gs[:, 0])
    axB = fig.add_subplot(gs[0, 1])
    axC = fig.add_subplot(gs[1, 1])

    # ---------- Panel A: lollipop ----------
    rows = sorted([p for p in papers if p["min_heavy_atom_A"] is not None], key=lambda p: p["min_heavy_atom_A"])
    y = np.arange(len(rows))
    dist = [p["min_heavy_atom_A"] for p in rows]
    col = [TERRA if p["has_clash_sub2A"] == "explicit" else GOLD for p in rows]
    axA.axvline(2.0, color=RED, ls="--", lw=1.4, zorder=1)
    axA.text(2.03, -0.66, "<2.0 Å threshold", color=RED, fontsize=8.0, fontweight="bold", va="top")
    for i, p in enumerate(rows):
        axA.plot([0, p["min_heavy_atom_A"]], [i, i], color=LIGHT, lw=1.3, zorder=2)
        axA.scatter([p["min_heavy_atom_A"]], [i], s=80, color=col[i], edgecolor="white", linewidth=0.9, zorder=3)
        axA.text(p["min_heavy_atom_A"] + 0.045, i, f"{p['min_heavy_atom_A']:.2f} Å", va="center", fontsize=7.7,
                 color=NAVY, fontweight="bold")
        axA.text(2.62, i, HAS_CLASH_MODELS[p["paper_id"]], va="center", fontsize=6.9, color=SLATE)
    axA.set_yticks(y)
    axA.set_yticklabels([f"#{p['paper_id']}" if p["paper_id"] not in ("292-P1", "292-P3") else p["paper_id"] for p in rows], fontsize=8.0)
    axA.set_xlim(0, 4.15)
    axA.set_ylim(-0.7, len(rows) - 0.3)
    axA.invert_yaxis()
    axA.set_xticks([0, 0.5, 1.0, 1.5, 2.0])
    axA.set_xlabel("minimum heavy-atom distance (Å)", fontsize=8.3)
    axA.grid(axis="x", alpha=0.15)
    panel_tag(axA, "A", "AF3 has_clash = 0.0 vs minimum heavy-atom distance (8 preprints)", y=1.03)
    hA = [Line2D([0], [0], marker="o", color="none", markerfacecolor=TERRA, markersize=8, label="explicit contradiction (7)"),
          Line2D([0], [0], marker="o", color="none", markerfacecolor=GOLD, markersize=8, label="borderline, not named as clash (#170)")]
    axA.legend(handles=hA, loc="upper center", bbox_to_anchor=(0.45, -0.13), ncol=2, fontsize=6.9, frameon=False)

    # ---------- Panel B: doughnut of AF3 preprints ----------
    n_explicit = len(S["has_clash_explicit_papers"])
    n_border = len(S["has_clash_borderline_papers"])
    n_af3 = S["papers_with_af3"]
    n_nodoc = n_af3 - n_explicit - n_border
    vals = [n_explicit, n_border, n_nodoc]
    labels = [f"explicit\n{n_explicit}", f"borderline\n{n_border}", f"not documented\n{n_nodoc}"]
    cols = [TERRA, GOLD, "#DDE4EB"]
    wedges, _ = axB.pie(vals, colors=cols, startangle=90, counterclock=False, center=(0, 0.12), radius=0.95,
                        wedgeprops=dict(width=0.34, edgecolor="white", linewidth=1.5))
    axB.text(0, 0.17, f"{n_explicit + n_border}/{n_af3}", ha="center", va="center", fontsize=17, fontweight="bold", color=NAVY)
    axB.text(0, -0.07, "AF3 preprints", ha="center", va="center", fontsize=7.4, color=SLATE)
    axB.legend(wedges, [f"explicit {n_explicit}", f"borderline {n_border}", f"not documented {n_nodoc}"],
               loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, fontsize=6.9, frameon=False,
               handletextpad=0.3, columnspacing=0.8)
    axB.set_aspect("equal")
    axB.axis("off")
    axB.text(0.5, 1.04, "B  Coverage among the 12 AF3 preprints", transform=axB.transAxes,
             ha="center", va="bottom", fontsize=9.4, fontweight="bold", color=NAVY)

    # ---------- Panel C: reported pair counts ----------
    axC.axis("off")
    lines = [
        ("#281", "4 pairs <1.0 Å; 9 pairs <1.5 Å (473 complex m4); 857 complex m3 0.72 Å"),
        ("#269", "A–C up to 48 pairs <2 Å; B–D 5–23 pairs"),
        ("#145", "up to 39 pairs <2 Å (shuffle m0); sub-2 Å in 9/10 models"),
        ("#129", "5–11 pairs (op); 2–4 pairs (opnt)"),
        ("#282", "4–20 pairs per model; maximum 42 (scrambled)"),
        ("#25, #270, #170", "pair counts not reported in the preprint [unverified detail]"),
    ]
    axC.text(0.0, 1.00, "C  Reported <2.0 Å heavy-atom pair counts", transform=axC.transAxes,
             ha="left", va="top", fontsize=9.2, fontweight="bold", color=NAVY)
    yv = 0.83
    for k, v in lines:
        axC.text(0.0, yv, k, transform=axC.transAxes, fontsize=7.0, fontweight="bold", color=TERRA_DARK if k != "#25, #270, #170" else SLATE,
                 ha="left", va="top")
        axC.text(0.225, yv, v, transform=axC.transAxes, fontsize=6.9, color=NAVY_SOFT, ha="left", va="top")
        yv -= 0.145
    axC.text(0.0, yv + 0.015, "Minimum in corpus: 0.32 Å (#281); borderline #170 1.62 Å",
             transform=axC.transAxes, fontsize=7.1, color=RED, fontweight="bold")

    save(fig, "fig3_has_clash_paradox", meta)


# ============================================================================
# Figure 4 — template status and shuffle negative controls
# ============================================================================
def figure4(dm: dict, agg: dict, meta: dict) -> None:
    papers = dm["papers"]
    S = dm["summary"]
    fig = plt.figure(figsize=(13.8, 8.1))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.95, 1.15], hspace=0.24, wspace=0.18,
                          left=0.06, right=0.985, top=0.93, bottom=0.075)
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])
    axC = fig.add_subplot(gs[1, :])

    # ---------- Panel A: template status bars (horizontal, clean labels) ----------
    axA.axis("off")
    axA.set_xlim(0, 16.5); axA.set_ylim(-1.35, 8.55)
    g1 = [
        ("template-free full", len(S["template_free_full_papers"]), GREEN, "#279, #270"),
        ("template-free partial (1/3 job)", len(S["template_free_partial_papers"]), TEAL, "#129, #282"),
        ("template ON only", len(S["template_on_only_papers"]), NAVY_SOFT, "8 preprints (4 audit n/r)"),
        ("no AF3", 1, LIGHT, "#292-P2"),
    ]
    g2 = [
        ("AFDB template circular", len(S["template_circular_papers"]), TERRA, "#279, #270, #129, #282"),
        ("non-circular control", len(S["template_non_circular_control_papers"]), GREEN, "#145"),
        ("template-informed control", len(S["template_informed_control_papers"]), GOLD, "#170, #269, #306"),
        ("audit not reported", len(S["template_audit_not_reported_papers"]), "#DDE4EB", "#292-P1, #292-P3, #281, #25"),
    ]
    ys1 = [7.2, 6.2, 5.2, 4.2]
    ys2 = [2.1, 1.1, 0.1, -0.9]
    yt, yl = [], []
    for yv, (name, n, c, sub) in zip(ys1, g1):
        axA.barh(yv, n, height=0.58, color=c, edgecolor="white", linewidth=0.8)
        axA.text(n + 0.25, yv, f"{n}", va="center", ha="left", fontsize=9.5, fontweight="bold",
                 color=SLATE if c == LIGHT else NAVY)
        axA.text(n + 1.05, yv, sub, va="center", ha="left", fontsize=6.6, color=SLATE)
        yt.append(yv); yl.append(name)
    for yv, (name, n, c, sub) in zip(ys2, g2):
        axA.barh(yv, n, height=0.58, color=c, edgecolor="white", linewidth=0.8)
        axA.text(n + 0.25, yv, f"{n}", va="center", ha="left", fontsize=9.5, fontweight="bold",
                 color=SLATE if c == "#DDE4EB" else NAVY)
        axA.text(n + 1.05, yv, sub, va="center", ha="left", fontsize=6.6, color=SLATE)
        yt.append(yv); yl.append(name)
    axA.set_yticks(yt); axA.set_yticklabels(yl, fontsize=7.1)
    axA.tick_params(axis="y", length=0, pad=3)
    axA.set_xticks([])
    axA.text(0, 8.15, "Template-free status (n=13 preprints)", fontsize=7.9, fontweight="bold", color=NAVY, va="center")
    axA.text(0, 3.05, "Template-audit outcome (n=12 AF3 preprints)", fontsize=7.9, fontweight="bold", color=NAVY, va="center")
    panel_tag(axA, "A", "Template status and template-audit outcome", y=1.045)

    # ---------- Panel B: shuffle outcome stacked bar ----------
    axB.set_xlim(0, 8); axB.set_ylim(-0.5, 1.25); axB.axis("off")
    n_ret = len(S["shuffle_retained_papers"])
    n_b = len(S["shuffle_borderline_papers"])
    axB.add_patch(Rectangle((0.03, 0.45), n_ret - 0.06, 0.48, facecolor=TEAL, edgecolor="white", linewidth=1.2))
    axB.add_patch(Rectangle((n_ret + 0.03, 0.45), n_b - 0.06, 0.48, facecolor=GOLD, edgecolor="white", linewidth=1.2))
    axB.text(n_ret / 2, 0.69, f"{n_ret}  same surface / pocket / contact retained", ha="center", va="center",
             fontsize=9.0, fontweight="bold", color="white")
    axB.text(n_ret + n_b / 2, 0.69, "1", ha="center", va="center", fontsize=12, fontweight="bold", color=NAVY)
    axB.text(n_ret / 2, 0.31, "#25 · #306 · #170 · #269 · #270 · #145 · #282", ha="center", va="top", fontsize=7.0, color=NAVY)
    axB.text(n_ret + n_b / 2, 0.31, "#129\nborderline*\n(collapsed)", ha="center", va="top", fontsize=6.6, color=GOLD_DARK)
    axB.text(0, 1.16, "B  Shuffle / scramble negative controls (8 preprints)", fontsize=9.6, fontweight="bold", color=NAVY)
    axB.text(0, 1.02, "* #129 scrambled dsDNA collapsed (ipTM 0.12-0.14) but operator-phosphate contact 0.61-1.33 Å limits distance metrics — classified borderline.",
             fontsize=6.5, color=SLATE, ha="left", va="top")
    axB.text(0, 0.02, "→ Even with low shuffled ipTM, shuffles occupy the same pocket/surface or retain contact geometry,\n   so contact-count or minimum-distance specificity claims fail (F4).",
             fontsize=6.8, color=NAVY_SOFT, ha="left", va="top")

    # ---------- Panel C: paired native vs shuffle ipTM ranges ----------
    order = ["25", "170", "306", "269", "270", "145", "129", "282"]
    by_id = {p["paper_id"]: p for p in papers}
    y = np.arange(len(order))
    for i, pid in enumerate(order):
        d = by_id[pid]["shuffle_iptm"]
        nat = d["native"]; shf = d["shuffle"]
        axC.plot(nat, [i + 0.13, i + 0.13], color=NAVY, lw=4.2, solid_capstyle="round")
        axC.plot(shf, [i - 0.13, i - 0.13], color=TERRA, lw=4.2, solid_capstyle="round")
        axC.text(max(nat[1], shf[1]) + 0.012, i, f"native {nat[0]:.2f}–{nat[1]:.2f}  |  shuffle {shf[0]:.2f}–{shf[1]:.2f}",
                 va="center", fontsize=6.9, color=NAVY)
    labels = []
    for pid in order:
        d = by_id[pid]["shuffle_iptm"]
        basis = "interface ipTM" if pid == "145" else "global ipTM"
        labels.append(f"#{pid}  ({basis})")
    axC.set_yticks(y); axC.set_yticklabels(labels, fontsize=7.7)
    axC.invert_yaxis()
    axC.set_xlim(0.05, 1.22)
    axC.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axC.set_xlabel("ipTM range across 5 models (one seed per job; descriptive only)", fontsize=8.1)
    axC.grid(axis="x", alpha=0.16)
    panel_tag(axC, "C", "Native (navy) vs shuffle/scramble (terracotta) paired ipTM ranges", y=1.035)
    hC = [Line2D([0], [0], color=NAVY, lw=4, label="native / designed"),
          Line2D([0], [0], color=TERRA, lw=4, label="shuffle / scramble")]
    axC.legend(handles=hC, loc="lower right", fontsize=7.0, frameon=False)

    save(fig, "fig4_template_and_shuffle", meta)


# ============================================================================
# Figure 5 — deleted UniProt records and self-falsification ledger
# ============================================================================
FALSIFICATION_OTHER = "other self-falsification / correction disclosure"


def figure5(dm: dict, agg: dict, meta: dict) -> None:
    papers = dm["papers"]
    S = dm["summary"]
    fig = plt.figure(figsize=(13.8, 7.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.28], height_ratios=[1.0, 0.85],
                          hspace=0.42, wspace=0.2, left=0.06, right=0.985, top=0.91, bottom=0.075)
    axA = fig.add_subplot(gs[:, 0])
    axB = fig.add_subplot(gs[0, 1])
    axC = fig.add_subplot(gs[1, 1])

    # ---------- Panel A: deleted UniProt by paper ----------
    del_by = S["deleted_uniprot_by_paper"]
    order = sorted(del_by, key=lambda k: (-del_by[k], k))
    y = np.arange(len(order))
    vals = [del_by[k] for k in order]
    cols = [RED if k == "170" else TERRA if k == "145" else TEAL for k in order]
    axA.barh(y, vals, color=cols, height=0.58)
    for i, k in enumerate(order):
        axA.text(vals[i] + 0.08, i, f"{vals[i]}", va="center", fontsize=10, fontweight="bold", color=NAVY)
        acc = next(p["deleted_uniprot_accessions"] for p in papers if p["paper_id"] == k)
        axA.text(vals[i] + 0.46, i, acc.replace("; ", ", "), va="center", fontsize=6.7, color=SLATE)
    axA.set_yticks(y); axA.set_yticklabels([f"#{k}" for k in order], fontsize=9.0)
    axA.invert_yaxis()
    axA.set_xlim(0, 7.2)
    axA.set_xlabel("number of Inactive/DELETED UniProt accessions", fontsize=8.2)
    axA.grid(axis="x", alpha=0.16)
    panel_tag(axA, "A", "Deleted UniProt records: 9 / 4 preprints", y=1.01)

    # ---------- Panel B: self-falsification items by paper ----------
    sf_by = S["self_falsification_items_by_paper"]
    claim = set(S["claim_withdrawal_papers"])
    ids = [p["paper_id"] for p in papers]
    vals = [sf_by[i] for i in ids]
    cols = [NAVY if i in claim else TEAL for i in ids]
    y = np.arange(len(ids))
    axB.bar(y, vals, color=cols, width=0.68)
    for i, v in enumerate(vals):
        axB.text(i, v + 0.08, str(v), ha="center", va="bottom", fontsize=7.5,
                 color=NAVY if ids[i] in claim else TEAL, fontweight="bold")
    axB.set_xticks(y); axB.set_xticklabels(ids, rotation=45, ha="right", fontsize=7.0)
    axB.set_ylim(0, 4.0)
    axB.set_ylabel("ledger items", fontsize=8.0)
    axB.grid(axis="y", alpha=0.16)
    panel_tag(axB, "B", "Self-falsification ledger items per preprint (23 items / 11 preprints)", y=1.035)
    hB = [Line2D([0], [0], color=NAVY, lw=6, label="claim withdrawal / downgrade (6 preprints)"),
          Line2D([0], [0], color=TEAL, lw=6, label="other self-falsification or correction disclosure (5 preprints)")]
    axB.legend(handles=hB, loc="upper right", fontsize=6.7, frameon=False)

    # ---------- Panel C: items split ----------
    claim_ids = [i for i in ids if i in claim]
    other_ids = [i for i in ids if (i not in claim) and sf_by[i] > 0]
    n_claim_items = sum(sf_by[i] for i in claim_ids)
    n_other_items = sum(sf_by[i] for i in other_ids)
    assert n_claim_items + n_other_items == S["self_falsification_items_total"] == 23
    axC.barh([0], [n_claim_items], color=NAVY, height=0.45, label=f"claim withdrawal: {n_claim_items} items / {len(claim_ids)} preprints")
    axC.barh([0], [n_other_items], left=[n_claim_items], color=TEAL, height=0.45,
             label=f"other disclosure: {n_other_items} items / {len(other_ids)} preprints")
    axC.text(n_claim_items / 2, 0, f"{n_claim_items} items · {len(claim_ids)} preprints", ha="center", va="center",
             color="white", fontsize=8.5, fontweight="bold")
    axC.text(n_claim_items + n_other_items / 2, 0, f"{n_other_items} items · {len(other_ids)} preprints", ha="center",
             va="center", color="white", fontsize=8.5, fontweight="bold")
    axC.set_yticks([])
    axC.set_xlim(0, 23)
    axC.set_xlabel("self-falsification ledger items (total 23)", fontsize=8.0)
    axC.set_ylim(-0.65, 0.65)
    axC.legend(loc="upper center", bbox_to_anchor=(0.5, 1.26), ncol=1, fontsize=6.9, frameon=False)
    axC.set_title("Items by claim-withdrawal status", loc="left", fontsize=9.2)
    axC.grid(axis="x", alpha=0.14)
    axC.text(0.995, 0.06, "2 preprints have 0 ledger items (292-P2, #306)", transform=axC.transAxes,
             ha="right", va="bottom", fontsize=6.8, color=SLATE)

    save(fig, "fig5_database_and_falsification", meta)


def main() -> None:
    dm, agg, meta = load()
    figure1(dm, agg, meta)
    figure2(dm, agg, meta)
    figure3(dm, agg, meta)
    figure4(dm, agg, meta)
    figure5(dm, agg, meta)
    print("all figures written")


if __name__ == "__main__":
    main()
