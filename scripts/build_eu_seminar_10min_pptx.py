"""Build the 2026-04-20 10-minute progress-seminar deck as a 16:9 PPTX.

Output: presentations/2026-04-20-progress-seminar-10min.pptx (override with --out).

Findings-forward recut of the 15-min 17 April deck. 9 content slides + 1 backup.
Primitives (palette, layout rects, textbox/table/figure helpers) are imported
from build_eu_seminar_pptx.py so the two decks share a visual language. Per-slide builders
below are specific to the 10-minute structure.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from build_eu_seminar_pptx import (
    ACCENT_COLOR,
    BODY_COLOR,
    BODY_FONT,
    MUTED_COLOR,
    SLIDE_H,
    SLIDE_W,
    TITLE_COLOR,
    TITLE_FONT,
    add_bullets,
    add_figure,
    add_footer,
    add_lead,
    add_paragraph_box,
    add_run,
    add_speaker_notes,
    add_table,
    add_title,
    blank_slide,
    parse_notes_by_slide,
    textbox,
)

BASE = Path(__file__).resolve().parent.parent
MD = BASE / "presentations" / "2026-04-20-progress-seminar-10min.md"
FIG = BASE / "figures"


# ──────────────────────────────────────────────────────────────
# Per-slide builders (10-minute deck)
# ──────────────────────────────────────────────────────────────


def slide_1_title(prs, notes):
    s = blank_slide(prs)
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(2.0), Inches(12.333), Inches(4.0)),
        anchor=MSO_ANCHOR.MIDDLE,
    )
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(
        p,
        "Does Market Power Suppress Regulation?",
        size=44,
        bold=True,
        color=TITLE_COLOR,
        font=TITLE_FONT,
    )
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(12)
    add_run(
        p2,
        "Big Tech Lobbying and the Enforcement Gap in EU Digital Sovereignty",
        size=26,
        italic=True,
        color=BODY_COLOR,
    )
    p2b = tf.add_paragraph()
    p2b.alignment = PP_ALIGN.CENTER
    p2b.space_before = Pt(18)
    add_run(
        p2b,
        "Preliminary: H2 (scrutiny-concentration) supported; "
        "H1 (suppression) not supported in baseline.",
        size=14,
        italic=True,
        color=ACCENT_COLOR,
    )
    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(24)
    add_run(
        p3,
        "Sarah Novotny  ·  MSc Political Science (Applied Social Data Science)",
        size=18,
        color=BODY_COLOR,
    )
    p4 = tf.add_paragraph()
    p4.alignment = PP_ALIGN.CENTER
    add_run(
        p4,
        "Trinity College Dublin  ·  Progress seminar  ·  April 2026",
        size=18,
        color=MUTED_COLOR,
    )
    add_speaker_notes(s, notes.get(1, ""))
    return s


def slide_2_rq(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Research question")
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(1.8), Inches(12.333), Inches(2.8)),
        anchor=MSO_ANCHOR.MIDDLE,
    )
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(
        p,
        "Do member states where Big Tech has greater economic presence "
        "and lobbying investment exhibit weaker enforcement of EU digital regulation?",
        size=26,
        bold=True,
        color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(5.0), Inches(12.333), Inches(2.2)),
        [
            ("Scope:  ", "GDPR, DMA, DSA  ·  EU-27  ·  2018–2025"),
            (
                "Motivating case:  ",
                "Ireland — one-stop-shop supervisor under GDPR; hosts EU HQs of Meta, "
                "Google, Apple, Microsoft, TikTok",
            ),
            ("Design:  ", "large-N observational; cross-sectional × temporal variation"),
        ],
        size=18,
    )
    add_speaker_notes(s, notes.get(2, ""))
    return s


def slide_3_hypotheses(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Competing hypotheses")
    add_lead(
        s,
        (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
        "Two traditions, opposite predictions.",
        size=22,
        color=TITLE_COLOR,
    )

    # H1 block
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(2.2), Inches(12.333), Inches(1.9)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(p, "H1 (suppression):  ", size=22, bold=True, color=ACCENT_COLOR)
    add_run(p, "β", size=22, italic=True, color=BODY_COLOR)
    add_run(p, "_Presence  <  0  ", size=22, color=BODY_COLOR)
    add_run(p, "— more presence ⇒ weaker enforcement", size=22, color=BODY_COLOR)
    p2 = tf.add_paragraph()
    p2.space_before = Pt(4)
    add_run(
        p2,
        "Regulatory-capture reading  (Stigler 1971 · Dal Bó 2006 · Culpepper 2011)",
        size=15,
        italic=True,
        color=MUTED_COLOR,
    )

    # H2 block
    tb2, tf2 = textbox(
        s,
        (Inches(0.5), Inches(4.3), Inches(12.333), Inches(1.9)),
        anchor=MSO_ANCHOR.TOP,
    )
    p3 = tf2.paragraphs[0]
    add_run(p3, "H2 (scrutiny-concentration):  ", size=22, bold=True, color=ACCENT_COLOR)
    add_run(p3, "β", size=22, italic=True, color=BODY_COLOR)
    add_run(p3, "_Presence  >  0  ", size=22, color=BODY_COLOR)
    add_run(p3, "— more presence ⇒ more enforcement attention", size=22, color=BODY_COLOR)
    p4 = tf2.add_paragraph()
    p4.space_before = Pt(4)
    add_run(
        p4,
        "Enforcement-follows-harm / bigger-target reading  "
        "(Dür, Marshall & Bernhagen 2019 · Lee & Liang 2025 · Culpepper & Thelen 2020)",
        size=15,
        italic=True,
        color=MUTED_COLOR,
    )

    # Footer statement
    add_paragraph_box(
        s,
        (Inches(0.5), Inches(6.5), Inches(12.333), Inches(0.8)),
        [
            [
                (
                    "Named as competing, not nested.  ",
                    {"bold": True, "size": 16, "color": TITLE_COLOR},
                ),
                (
                    "The empirics arbitrate.",
                    {"italic": True, "size": 16, "color": BODY_COLOR},
                ),
            ]
        ],
    )
    add_speaker_notes(s, notes.get(3, ""))
    return s


def slide_4_litgap(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Literature gap")
    add_lead(
        s,
        (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.5)),
        "Two traditions — and the gap they leave.",
        size=20,
        color=TITLE_COLOR,
    )

    # Two columns
    L_LEFT = Inches(0.5)
    R_LEFT = Inches(6.9)
    COL_W = Inches(5.9)
    COL_TOP = Inches(2.0)

    # Left: capture side
    add_lead(
        s,
        (L_LEFT, COL_TOP, COL_W, Inches(0.4)),
        "Capture side",
        size=18,
        color=ACCENT_COLOR,
    )
    add_bullets(
        s,
        (L_LEFT, Inches(2.45), COL_W, Inches(3.6)),
        [
            ("Stigler 1971 · Dal Bó 2006  ", "— classical regulatory capture"),
            (
                "Culpepper 2011  ",
                "Quiet Politics — structural business power in low-salience technical venues",
            ),
            ("Culpepper & Reinke 2014  ", "— structural power and bank bailouts"),
        ],
        size=14,
    )

    # Right: complicating side
    add_lead(
        s,
        (R_LEFT, COL_TOP, COL_W, Inches(0.4)),
        "Complicating side",
        size=18,
        color=ACCENT_COLOR,
    )
    add_bullets(
        s,
        (R_LEFT, Inches(2.45), COL_W, Inches(3.6)),
        [
            (
                "Dür, Marshall & Bernhagen 2019  ",
                "— business less influential than citizen groups on EU outcomes",
            ),
            (
                "Culpepper & Thelen 2020  ",
                "Amazon Primed — platform power via consumer allegiance, not lobbying spend",
            ),
            (
                "Lee & Liang 2025  ",
                "— published scrutiny-concentration analog: lobbying firms attract more scrutiny",
            ),
        ],
        size=14,
    )

    # Gap statement
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(6.2), Inches(12.333), Inches(1.0)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(p, "Gap:  ", size=18, bold=True, color=ACCENT_COLOR)
    add_run(
        p,
        "no large-N country-year operationalisation of digital-regulation enforcement as a DV.",
        size=18,
        color=BODY_COLOR,
    )
    add_speaker_notes(s, notes.get(4, ""))
    return s


def slide_5_operationalization(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Operationalization")
    add_lead(
        s,
        (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.5)),
        "Panel: EU-27 × 2018–2025  (N = 189–216 country-years)",
        size=20,
        color=TITLE_COLOR,
    )
    add_table(
        s,
        (Inches(0.5), Inches(2.0), Inches(12.333), Inches(4.2)),
        headers=["Role", "Variable", "Source", "Coverage"],
        rows=[
            [
                "DV",
                "GDPR enforcement intensity (count, value, value-per-capita)",
                "CMS Enforcement Tracker",
                "2,900 EU-27 fines · €5.93B",
            ],
            [
                "IV₁",
                "Big Tech subsidiary count, HQ indicator",
                "Orbis (184 entities, 13 parents)",
                "Snapshot (time-invariant)",
            ],
            [
                "IV₂",
                "Lobbying cost, Commissioner meetings",
                "IntegrityWatch.eu / TR",
                "1,452 meetings · 3 Commissions",
            ],
            [
                "Controls",
                "GDP per capita, gov effectiveness, legal tradition, EU tenure",
                "Eurostat · WGI · La Porta · manual",
                "EU-27 × 2018–2025",
            ],
        ],
        header_size=13,
        body_size=11,
    )
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(6.4), Inches(12.333), Inches(0.9)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(p, "Sample:  ", size=16, bold=True, color=ACCENT_COLOR)
    add_run(
        p,
        "13 non-EU companies formally designated by the EC as DMA gatekeepers or DSA VLOPs. "
        "Principled, replicable, aligned with the RQ.",
        size=16,
        color=BODY_COLOR,
    )
    add_speaker_notes(s, notes.get(5, ""))
    return s


def slide_6_data(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Data: provenance, options, challenges")
    add_lead(
        s,
        (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.5)),
        "Three things the data forces me to decide about.",
        size=20,
        color=TITLE_COLOR,
    )

    # Item 1
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(2.0), Inches(12.333), Inches(1.5)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(p, "1.  Orbis snapshot ⇒ time-invariant IV.  ",
            size=16, bold=True, color=ACCENT_COLOR)
    add_run(
        p,
        "Subsidiary counts fixed at pull date. Country FE mechanically absorbs the "
        "IV of interest.  ",
        size=16,
        color=BODY_COLOR,
    )
    p2 = tf.add_paragraph()
    p2.space_before = Pt(3)
    add_run(p2, "Resolution:  ", size=14, bold=True, color=TITLE_COLOR)
    add_run(
        p2,
        "primary spec = year FE only; country + year FE kept as sensitivity "
        "(PROCESS_LOG entry 20; La Porta/Shleifer 2008 template).",
        size=14,
        italic=True,
        color=BODY_COLOR,
    )

    # Item 2
    tb2, tf2 = textbox(
        s,
        (Inches(0.5), Inches(3.6), Inches(12.333), Inches(1.2)),
        anchor=MSO_ANCHOR.TOP,
    )
    p3 = tf2.paragraphs[0]
    add_run(p3, "2.  LobbyFacts dead, TR API defunct ⇒ IntegrityWatch.  ",
            size=16, bold=True, color=ACCENT_COLOR)
    add_run(
        p3,
        "Canonical sources non-functional; IntegrityWatch (TI-EU) is the working path. "
        "Coverage complete; declared costs in ranges.",
        size=16,
        color=BODY_COLOR,
    )

    # Item 3
    tb3, tf3 = textbox(
        s,
        (Inches(0.5), Inches(5.1), Inches(12.333), Inches(2.0)),
        anchor=MSO_ANCHOR.TOP,
    )
    p4 = tf3.paragraphs[0]
    add_run(
        p4,
        "3.  Three known data issues surfaced in peer review  ",
        size=16,
        bold=True,
        color=ACCENT_COLOR,
    )
    add_run(p4, "(flagged transparently):", size=16, color=BODY_COLOR)
    for bullet_text in [
        (
            "NL case-mapping fix  ",
            "(entry 23): 'THE NETHERLANDS' vs 'NETHERLANDS' — +42 fines / €353M restored",
        ),
        (
            "WGI 2025 missing  ",
            "— 12.5% of panel; 2024 now available after March 2026 revision",
        ),
        (
            "X Corp withdrew from TR post-acquisition  ",
            "— meetings continue; declared costs stop",
        ),
    ]:
        label, body = bullet_text
        p_b = tf3.add_paragraph()
        p_b.space_before = Pt(3)
        add_run(p_b, "   •  ", size=14, color=ACCENT_COLOR)
        add_run(p_b, label, size=14, bold=True, color=BODY_COLOR)
        add_run(p_b, body, size=14, color=BODY_COLOR)
    add_speaker_notes(s, notes.get(6, ""))
    return s


def slide_7_findings(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Preliminary findings")
    add_lead(
        s,
        (Inches(0.5), Inches(1.25), Inches(12.333), Inches(0.4)),
        "Ireland is a conduit, not an enforcer — and the signal points H2, not H1.",
        size=18,
        color=ACCENT_COLOR,
    )

    # Two columns: left = Ireland pattern bullets; right = regression table + reading
    L_LEFT = Inches(0.5)
    R_LEFT = Inches(7.1)
    L_WIDTH = Inches(6.4)
    R_WIDTH = Inches(5.733)

    # Left column — Ireland pattern
    add_lead(
        s,
        (L_LEFT, Inches(1.8), L_WIDTH, Inches(0.35)),
        "The Ireland pattern (descriptive)",
        size=14,
        color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (L_LEFT, Inches(2.2), L_WIDTH, Inches(3.0)),
        [
            ("Irish DPC:  ", "68% of EU-27 fine value = €4.04B"),
            (
                "= 14 cross-border decisions  ",
                "vs. 4 firms (Meta · TikTok · LinkedIn · X)",
            ),
            (
                "Domestic IE enforcement:  ",
                "€3.3M / 0.1% of EU-27 value",
            ),
            (
                "9 of 13 sample firms  ",
                "received zero IE fines across 2018–2025",
            ),
        ],
        size=13,
    )
    # Figure below bullets on the left
    add_figure(
        s,
        (L_LEFT, Inches(5.1), L_WIDTH, Inches(2.2)),
        FIG / "enforcement_timeseries_ie_split.png",
        caption="IE: cross-border (thesis-sample) vs. domestic",
    )

    # Right column — regression
    add_lead(
        s,
        (R_LEFT, Inches(1.8), R_WIDTH, Inches(0.35)),
        "Baseline regression  (N = 189)",
        size=14,
        color=TITLE_COLOR,
    )
    tb, tf = textbox(
        s,
        (R_LEFT, Inches(2.15), R_WIDTH, Inches(0.35)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(
        p,
        "log(fine_total+1) OLS · year FE · cluster-robust SE on country",
        size=11,
        italic=True,
        color=MUTED_COLOR,
    )
    add_table(
        s,
        (R_LEFT, Inches(2.55), R_WIDTH, Inches(1.8)),
        headers=["IV", "Baseline β", "R2 ex IE-CB β", "Reads as"],
        rows=[
            ["num_bigtech_subsidiaries", "+0.42 ***", "+0.35 ***", "H2 supported"],
            ["hosts_bigtech_hq", "−5.0 (3.9)", "−5.0 (3.9)", "n.s."],
        ],
        header_size=11,
        body_size=11,
    )
    # Reading
    tb2, tf2 = textbox(
        s,
        (R_LEFT, Inches(4.55), R_WIDTH, Inches(1.8)),
        anchor=MSO_ANCHOR.TOP,
    )
    p2 = tf2.paragraphs[0]
    add_run(p2, "Dynamic interactions  ", size=12, bold=True, color=ACCENT_COLOR)
    add_run(
        p2,
        "(backup slide 10, pulled up for Q&A) point the same direction.",
        size=12,
        color=BODY_COLOR,
    )
    p3 = tf2.add_paragraph()
    p3.space_before = Pt(8)
    add_run(
        p3,
        "Under H1 we expect β < 0.  We see β > 0.",
        size=13,
        bold=True,
        color=TITLE_COLOR,
    )
    p4 = tf2.add_paragraph()
    p4.space_before = Pt(8)
    add_run(
        p4,
        "Consistent with Dür/Marshall/Bernhagen, Lee & Liang, Culpepper & Thelen "
        "— not an orphan finding.",
        size=11,
        italic=True,
        color=MUTED_COLOR,
    )
    add_speaker_notes(s, notes.get(7, ""))
    return s


def slide_8_limits(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Limitations, open questions, next steps")

    # Known limitations
    add_lead(
        s,
        (Inches(0.5), Inches(1.25), Inches(12.333), Inches(0.35)),
        "Known limitations",
        size=16,
        color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(1.65), Inches(12.333), Inches(1.35)),
        [
            (
                "Lobbying is EU-level, not country-level  ",
                "— core IV is presence; lobbying is contextual",
            ),
            (
                "Orbis snapshot  ",
                "⇒ cross-country identification, not within-country temporal",
            ),
            (
                "DMA/DSA enforcement data thin  ",
                "— GDPR is the analytical workhorse",
            ),
        ],
        size=12,
    )

    # Open questions
    add_lead(
        s,
        (Inches(0.5), Inches(3.15), Inches(12.333), Inches(0.35)),
        "Two methodological questions for the panel",
        size=16,
        color=ACCENT_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(3.55), Inches(12.333), Inches(1.6)),
        [
            (
                "1.  WGI 2025 missingness  ",
                "(12.5% of panel): drop 2025 from WGI specs / forward-fill from 2024 / "
                "multiple imputation?",
            ),
            (
                "2.  X Corp post-TR withdrawal:  ",
                "listwise delete / impute from last Twitter cost / "
                "structural-zero + disclosure-refusal dummy?",
            ),
        ],
        size=12,
    )

    # Next steps
    add_lead(
        s,
        (Inches(0.5), Inches(5.3), Inches(12.333), Inches(0.35)),
        "Next steps",
        size=16,
        color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(5.7), Inches(12.333), Inches(1.7)),
        [
            (
                "1.  Country-varying lobbying  ",
                "from national registers (FR HATVP · IE lobbying.ie · DE Lobbyregister)",
            ),
            (
                "2.  Method fixes:  ",
                "Poisson-PPML primary (Cohn/Liu/Wardlaw 2022; Chen & Roth 2024); "
                "wild-cluster-bootstrap for N=27 (MacKinnon & Webb 2018)",
            ),
            (
                "3.  DPA budget/staffing extraction  ",
                "from FRA/EDPB reports → institutional-capacity control",
            ),
        ],
        size=12,
    )
    add_speaker_notes(s, notes.get(8, ""))
    return s


def slide_9_questions(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Questions")
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(2.0), Inches(12.333), Inches(3.0)),
        anchor=MSO_ANCHOR.MIDDLE,
    )
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(p, "Thank you.", size=44, bold=True, color=TITLE_COLOR)
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(24)
    add_run(p2, "Happy to discuss.", size=22, italic=True, color=BODY_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(5.3), Inches(12.333), Inches(1.8)),
        [
            (
                "Full pipeline + decision log:  ",
                "github.com/sarahnovotny/research (private); 24 PROCESS_LOG entries",
            ),
            (
                "Preliminary regression + dynamic interactions:  ",
                "outputs/preliminary_ols.md",
            ),
            ("Precursor:  ", "QTA final project on EU consultation framings"),
            (
                "Backup slide 10 available  ",
                "for dynamic-interaction evidence",
            ),
        ],
        size=14,
    )
    add_speaker_notes(s, notes.get(9, ""))
    return s


def slide_10_backup_interactions(prs, notes):
    """Backup slide — held in reserve for Q&A on dynamic interaction evidence."""
    s = blank_slide(prs)
    add_title(s, "Backup: Dynamic interaction evidence")

    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(1.15), Inches(12.333), Inches(0.35)),
        anchor=MSO_ANCHOR.MIDDLE,
    )
    p = tf.paragraphs[0]
    add_run(
        p,
        "Not part of the 10-min talk — reserve for Q&A. Identification: country-varying "
        "IV × year-varying treatment → country × year variation survives year FE. "
        "Cluster-robust SE on country_code.",
        size=12,
        italic=True,
        color=MUTED_COLOR,
    )

    add_table(
        s,
        (Inches(0.5), Inches(1.7), Inches(12.333), Inches(1.8)),
        ["Spec", "Interaction term", "β (SE)", "p", "Direction under H1"],
        [
            [
                "5",
                "subs × post-GDPR (year ≥ 2019)",
                "+0.343 (0.129)",
                "0.008",
                "opposite — H1 predicts < 0",
            ],
            [
                "6",
                "subs × post-DMA/DSA (year ≥ 2024)",
                "+0.263 (0.096)",
                "0.006",
                "opposite — H1 predicts < 0",
            ],
            [
                "7",
                "lobbying × hosts_bigtech_hq (IE/LU/NL)",
                "+5.24e-7 (1.83e-7)",
                "0.004",
                "opposite — H1 predicts < 0",
            ],
        ],
        header_size=12,
        body_size=12,
    )

    add_lead(
        s,
        (Inches(0.5), Inches(3.7), Inches(12.333), Inches(0.35)),
        "Reading",
        size=16,
        color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(4.1), Inches(12.333), Inches(1.6)),
        [
            (
                "Specs 5 + 6:  ",
                "presence-enforcement link amplifies post-treatment. "
                "Pre-GDPR (2018 only) subs β = +0.12 (n.s.); post-GDPR total = +0.47. "
                "Pre-DMA/DSA +0.38***; post-2024 total = +0.64.",
            ),
            (
                "Spec 7:  ",
                "in EU-HQ-host states (IE/LU/NL), each €1 of aggregate EU Big Tech "
                "lobbying → more enforcement than in non-HQ states, not less.",
            ),
            (
                "All three:  ",
                "opposite the H1 (suppression) direction. H1 not supported.",
            ),
        ],
        size=12,
    )

    add_lead(
        s,
        (Inches(0.5), Inches(5.8), Inches(12.333), Inches(0.35)),
        "Caveat on spec 7 (methodologically important)",
        size=14,
        color=ACCENT_COLOR,
    )
    tb, tf = textbox(
        s,
        (Inches(0.5), Inches(6.15), Inches(12.333), Inches(1.05)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(
        p,
        "Lobbying is EU-level (same value every country in a given year). Spec 7 captures "
        "the temporal correlation between rising aggregate EU lobbying (€23M→€43M over "
        "2018–2024) and IE's 14 cross-border fines landing 2021–2025. Directionally "
        "disconfirms H1; does not positively confirm an H2 lobbying mechanism. Clean "
        "identification needs country-varying lobbying (dissertation scope).",
        size=11,
        color=BODY_COLOR,
    )
    p2 = tf.add_paragraph()
    p2.space_before = Pt(4)
    add_run(
        p2,
        "Spec 5 thin pre-period (2018 only); Spec 6 unbalanced (6 pre, 1 post). "
        "Parallel-trends test + event-study deferred to dissertation.",
        size=10,
        italic=True,
        color=MUTED_COLOR,
    )
    add_speaker_notes(s, notes.get(10, ""))
    return s


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────


BUILDERS = [
    slide_1_title,
    slide_2_rq,
    slide_3_hypotheses,
    slide_4_litgap,
    slide_5_operationalization,
    slide_6_data,
    slide_7_findings,
    slide_8_limits,
    slide_9_questions,
    slide_10_backup_interactions,
]


def build(out_path: Path):
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    notes = parse_notes_by_slide(MD)
    n_total = len(BUILDERS)
    for i, builder in enumerate(BUILDERS, start=1):
        s = builder(prs, notes)
        if i != 1 and i != n_total:
            add_footer(s, i, n_total)
    prs.save(str(out_path))
    return out_path


if __name__ == "__main__":
    default_out = BASE / "presentations" / "2026-04-20-progress-seminar-10min.pptx"
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(default_out))
    args = ap.parse_args()
    out = build(Path(args.out))
    print(f"Wrote {out} ({out.stat().st_size:,} bytes)")
