"""Build the ASDS progress-seminar deck as a 16:9 PPTX via python-pptx.

Output: presentations/2026-04-17-progress-seminar.pptx (override with --out).

Speaker notes are parsed from the markdown deck's `::: notes` fenced divs
and written to each slide's notes pane via `slide.notes_slide.notes_text_frame`.
Slide bodies are hand-laid-out in Python — explicit text-box / table / picture
coordinates, no pandoc autolayout. The markdown remains the script-to-read
source; this file is the visual-deliverable source.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parent.parent
MD = BASE / "presentations" / "2026-04-17-progress-seminar.md"
FIG = BASE / "figures"

# Widescreen 16:9
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN = Inches(0.5)

# Layout rectangles (left, top, width, height)
TITLE_RECT = (Inches(0.5), Inches(0.3), Inches(12.333), Inches(0.8))
BODY_RECT = (Inches(0.5), Inches(1.3), Inches(12.333), Inches(5.9))
# Split slides: bullets up top, figure below
BULLET_HALF_RECT = (Inches(0.5), Inches(1.3), Inches(12.333), Inches(2.5))
FIGURE_HALF_RECT = (Inches(0.5), Inches(4.0), Inches(12.333), Inches(3.2))
# Footer (slide number)
FOOTER_RECT = (Inches(12.4), Inches(7.1), Inches(0.8), Inches(0.3))

# Palette
TITLE_COLOR = RGBColor(0x1A, 0x2B, 0x4A)
BODY_COLOR = RGBColor(0x1F, 0x1F, 0x1F)
ACCENT_COLOR = RGBColor(0xA4, 0x00, 0x00)
MUTED_COLOR = RGBColor(0x66, 0x66, 0x66)
TABLE_HEADER_BG = RGBColor(0x1A, 0x2B, 0x4A)
TABLE_HEADER_FG = RGBColor(0xFF, 0xFF, 0xFF)
TABLE_ROW_ALT = RGBColor(0xF4, 0xF6, 0xFA)

TITLE_FONT = "Calibri"
BODY_FONT = "Calibri"


# ──────────────────────────────────────────────────────────────
# Markdown parser (for titles + speaker notes only)
# ──────────────────────────────────────────────────────────────


def parse_notes_by_slide(md_path: Path) -> dict[int, str]:
    """Return {slide_number: speaker_notes_text} parsed from the markdown."""
    text = md_path.read_text()
    notes: dict[int, str] = {}
    # For each "## Slide N — ..." block, find its ::: notes div
    slide_iter = list(re.finditer(r"^## Slide (\d+) — .+$", text, re.MULTILINE))
    for i, m in enumerate(slide_iter):
        start = m.end()
        end = slide_iter[i + 1].start() if i + 1 < len(slide_iter) else len(text)
        section = text[start:end]
        n = int(m.group(1))
        note_match = re.search(r"::: notes\n(.*?)\n:::", section, re.DOTALL)
        if note_match:
            notes[n] = note_match.group(1).strip()
    return notes


# ──────────────────────────────────────────────────────────────
# Layout primitives
# ──────────────────────────────────────────────────────────────


def blank_slide(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def textbox(
    slide,
    rect,
    *,
    anchor=MSO_ANCHOR.TOP,
):
    left, top, width, height = rect
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    return tb, tf


def add_run(
    paragraph,
    text,
    *,
    size=18,
    bold=False,
    italic=False,
    color=BODY_COLOR,
    font=BODY_FONT,
):
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return run


def first_or_new_paragraph(tf, first_flag):
    if first_flag:
        return tf.paragraphs[0], False
    return tf.add_paragraph(), False


def add_title(slide, title_text):
    tb, tf = textbox(slide, TITLE_RECT, anchor=MSO_ANCHOR.MIDDLE)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    add_run(p, title_text, size=32, bold=True, color=TITLE_COLOR, font=TITLE_FONT)
    # Thin accent line below title (optional flourish — skip for simplicity)


def add_footer(slide, n_current, n_total):
    tb, tf = textbox(slide, FOOTER_RECT, anchor=MSO_ANCHOR.MIDDLE)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    add_run(p, f"{n_current} / {n_total}", size=10, color=MUTED_COLOR)


def add_speaker_notes(slide, notes_text: str):
    if not notes_text:
        return
    tf = slide.notes_slide.notes_text_frame
    tf.clear()
    # Normalise: drop surrounding double-quotes that the markdown used
    # to signal read-aloud prose.
    cleaned_paragraphs = []
    for para in notes_text.split("\n\n"):
        para = para.strip()
        if not para:
            continue
        # Strip wrapping quotes if present
        if len(para) >= 2 and para[0] in "\"“" and para[-1] in "\"”":
            para = para[1:-1].strip()
        cleaned_paragraphs.append(para)
    for i, para in enumerate(cleaned_paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        add_run(p, para, size=12, color=BODY_COLOR)


# ──────────────────────────────────────────────────────────────
# Content primitives
# ──────────────────────────────────────────────────────────────


def add_bullets(slide, rect, items, *, size=18, indent="•  "):
    """Render a list of bullet items (strings or (label, body) tuples).

    If an item is a tuple, its label renders bold followed by its body.
    """
    tb, tf = textbox(slide, rect, anchor=MSO_ANCHOR.TOP)
    first = True
    for item in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(6)
        if isinstance(item, tuple):
            label, body = item
            add_run(p, indent, size=size, color=ACCENT_COLOR)
            add_run(p, label, size=size, bold=True, color=BODY_COLOR)
            if body:
                add_run(p, body, size=size, color=BODY_COLOR)
        else:
            add_run(p, indent, size=size, color=ACCENT_COLOR)
            add_run(p, item, size=size, color=BODY_COLOR)
    return tb


def add_lead(slide, rect, text, *, size=22, bold=True, color=None):
    tb, tf = textbox(slide, rect, anchor=MSO_ANCHOR.TOP)
    p = tf.paragraphs[0]
    add_run(p, text, size=size, bold=bold, color=color or BODY_COLOR)
    return tb


def add_paragraph_box(slide, rect, paragraphs, *, size=16, color=None):
    """Multi-paragraph text box. `paragraphs` is a list of strings or runs-lists."""
    tb, tf = textbox(slide, rect, anchor=MSO_ANCHOR.TOP)
    first = True
    for para in paragraphs:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(4)
        if isinstance(para, str):
            add_run(p, para, size=size, color=color or BODY_COLOR)
        else:
            # List of (text, {bold,italic,color,size}) runs
            for text_chunk, opts in para:
                add_run(
                    p,
                    text_chunk,
                    size=opts.get("size", size),
                    bold=opts.get("bold", False),
                    italic=opts.get("italic", False),
                    color=opts.get("color", color or BODY_COLOR),
                )
    return tb


def add_table(slide, rect, headers, rows, *, header_size=14, body_size=12):
    left, top, width, height = rect
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    tbl = tbl_shape.table
    # Header row
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = TABLE_HEADER_BG
        tf = cell.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        add_run(p, h, size=header_size, bold=True, color=TABLE_HEADER_FG, font=BODY_FONT)
    # Body rows
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = TABLE_ROW_ALT
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            tf = cell.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            add_run(p, val, size=body_size, color=BODY_COLOR, font=BODY_FONT)
    return tbl_shape


def add_figure(slide, rect, image_path, *, caption=None):
    """Fit an image within `rect` preserving aspect ratio, centred."""
    from PIL import Image  # lazy import; Pillow is already a pandas dep

    left, top, rect_w, rect_h = rect
    cap_h = Inches(0.35) if caption else Inches(0)
    img_area_h = rect_h - cap_h

    native_w, native_h = Image.open(image_path).size
    aspect = native_w / native_h

    # Fit preserving aspect: width-constrained vs height-constrained
    scale_w = rect_w / aspect     # height if we match width
    scale_h = img_area_h * aspect # width if we match height

    if scale_w <= img_area_h:
        # Width-constrained
        draw_w = rect_w
        draw_h = scale_w
    else:
        # Height-constrained
        draw_w = scale_h
        draw_h = img_area_h

    draw_left = left + (rect_w - draw_w) // 2
    draw_top = top + (img_area_h - draw_h) // 2

    pic = slide.shapes.add_picture(
        str(image_path), draw_left, draw_top, width=draw_w, height=draw_h
    )
    if caption:
        cap_rect = (left, top + img_area_h, rect_w, cap_h)
        tb, tf = textbox(slide, cap_rect, anchor=MSO_ANCHOR.MIDDLE)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        add_run(p, caption, size=11, italic=True, color=MUTED_COLOR)
    return pic


# ──────────────────────────────────────────────────────────────
# Per-slide builders
# ──────────────────────────────────────────────────────────────


def slide_1_title(prs, notes):
    s = blank_slide(prs)
    # Centered vertical block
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
        "Preliminary evidence (2026-04-20): H1 suppression not supported in baseline; "
        "single H2 signal present. Full reading on slide 12.",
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
    add_run(p4, "Trinity College Dublin  ·  Progress seminar  ·  April 2026",
            size=18, color=MUTED_COLOR)
    add_speaker_notes(s, notes.get(1, ""))
    return s


def slide_2_puzzle(prs, notes):
    s = blank_slide(prs)
    add_title(s, "The puzzle")
    add_lead(s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
             "A specific case, and a pattern", size=22, color=TITLE_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(2.0), Inches(12.333), Inches(5.0)),
        [
            "Ireland hosts the EU headquarters of Meta, Google, Apple, Microsoft, ByteDance — and is the one-stop-shop supervisor under GDPR",
            "€151 million in digital industry lobbying in Brussels by 2025 — a 56% increase since 2021",
            "733 organisations registered as lobbying on EU digital policy",
            "Ireland's Data Protection Commissioner: a former Meta lobbyist",
        ],
        size=20,
    )
    add_speaker_notes(s, notes.get(2, ""))
    return s


def slide_3_rq(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Research question")
    tb, tf = textbox(
        s, (Inches(0.5), Inches(1.8), Inches(12.333), Inches(3.0)),
        anchor=MSO_ANCHOR.MIDDLE,
    )
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(
        p,
        "Do member states where Big Tech has greater economic presence and lobbying investment "
        "exhibit weaker enforcement of EU digital regulation?",
        size=26, bold=True, color=TITLE_COLOR,
    )
    # Metadata below
    add_bullets(
        s,
        (Inches(0.5), Inches(5.2), Inches(12.333), Inches(2.0)),
        [
            ("Scope:  ", "GDPR, DMA, DSA"),
            ("Design:  ", "large-N observational, cross-national, EU-27"),
            ("Period:  ", "2018–2025"),
        ],
        size=20,
    )
    add_speaker_notes(s, notes.get(3, ""))
    return s


def slide_4_why(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Why this matters")
    add_lead(s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
             "Regulatory capture in a multi-level governance system", size=22, color=TITLE_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(2.0), Inches(12.333), Inches(5.0)),
        [
            "EU writes the rules; member states enforce them",
            "Enforcement variation is a feature, not a bug — but it creates leverage",
            "If structural power converts to enforcement suppression, the EU's digital sovereignty agenda may be legislation without enforcement",
            "Tests classical regulatory-capture theory (Stigler 1971, Dal Bó 2006) in a transnational multi-level setting",
        ],
        size=20,
    )
    add_speaker_notes(s, notes.get(4, ""))
    return s


def slide_5_design(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Research design")
    add_lead(
        s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
        "Panel design: EU-27 × 2018–2025 (N = 216 country-years)",
        size=22, color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(2.0), Inches(12.333), Inches(2.5)),
        [
            ("1.  Cross-sectional:  ", "hosts of Big Tech EU HQ (IE, LU, NL) vs. states with no presence"),
            ("2.  Temporal:  ", "staggered regulation (GDPR 2018 · DSA 2024 · DMA 2024)"),
        ],
        size=20,
        indent="",
    )
    add_paragraph_box(
        s,
        (Inches(0.5), Inches(4.0), Inches(12.333), Inches(0.7)),
        [[("Core test:  ", {"bold": True, "color": ACCENT_COLOR, "size": 18}),
          ("does enforcement lag in high-footprint states after new regulation kicks in?",
           {"size": 18, "color": BODY_COLOR})]],
    )
    add_lead(s, (Inches(0.5), Inches(5.0), Inches(12.333), Inches(0.5)),
             "Threats addressed:", size=18, color=TITLE_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(5.5), Inches(12.333), Inches(1.7)),
        [
            "Reverse causality  →  lagged specifications",
            "Omitted variables  →  country fixed effects + institutional capacity controls",
        ],
        size=18,
    )
    add_speaker_notes(s, notes.get(5, ""))
    return s


def slide_6_scope(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Company scope")
    add_lead(
        s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
        "Anchored on the EU's own designations (N = 13 non-EU companies)",
        size=22, color=TITLE_COLOR,
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(2.1), Inches(12.333), Inches(0.6)),
        [[("DMA gatekeepers (7):  ", {"bold": True, "color": ACCENT_COLOR, "size": 18}),
          ("Alphabet · Amazon · Apple · ByteDance · Meta · Microsoft · Booking Holdings",
           {"size": 18, "color": BODY_COLOR})]],
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(2.8), Inches(12.333), Inches(0.6)),
        [[("DSA-only VLOPs (6):  ", {"bold": True, "color": ACCENT_COLOR, "size": 18}),
          ("X Corp · Snap · Pinterest · Alibaba · PDD (Temu) · Roadget (Shein)",
           {"size": 18, "color": BODY_COLOR})]],
    )
    add_lead(s, (Inches(0.5), Inches(3.8), Inches(12.333), Inches(0.5)),
             "Why anchor on EC designations?", size=18, color=TITLE_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(4.3), Inches(12.333), Inches(3.0)),
        [
            "Principled and replicable — no 'why X not Y?' critique",
            "Directly aligned with the RQ (these are the regulatory targets)",
            "EU-headquartered firms (Zalando) excluded — framing is about foreign pressure",
            "Non-commercial (Wikimedia) and adult platforms excluded — different regulatory logic",
        ],
        size=17,
    )
    add_speaker_notes(s, notes.get(6, ""))
    return s


def slide_7_dv(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Dependent variable: GDPR enforcement")
    add_lead(
        s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.5)),
        "CMS Enforcement Tracker — 2,868 EU-27 fines, 2018–2025",
        size=20, color=TITLE_COLOR,
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(1.85), Inches(12.333), Inches(0.35)),
        [[("(filtered from 3,082 raw; includes 42 NL fines restored 2026-04-20, entry 23)",
           {"italic": True, "size": 14, "color": MUTED_COLOR})]],
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(2.3), Inches(12.333), Inches(1.2)),
        [
            ("Total fine value:  ", "€5.93 billion"),
            ("Ireland: 72% of all EU-27 fine value  ", "(€4.04 B) — cross-border against Meta, TikTok, LinkedIn, X/Twitter"),
            ("Spain: 36% of all fines by count  ", "(1,055 small domestic actions)"),
        ],
        size=15,
    )
    add_figure(
        s,
        (Inches(0.5), Inches(3.5), Inches(12.333), Inches(3.3)),
        FIG / "enforcement_timeseries.png",
        caption="Annual GDPR fine count + total value, EU-27, 2018–2025, stacked by country",
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(7.0), Inches(12.333), Inches(0.4)),
        [[("Limitation:  ", {"bold": True, "size": 11, "color": ACCENT_COLOR}),
          ("CMS is curated; smaller DPA decisions may be missing. Cross-validated against GDPRhub (noyb).",
           {"size": 11, "color": MUTED_COLOR})]],
    )
    add_speaker_notes(s, notes.get(7, ""))
    return s


def slide_8_presence(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Independent variable: corporate presence")
    add_lead(
        s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
        "Orbis-sourced subsidiary mapping — 184 unique EU-27 entities across 13 parents",
        size=20, color=TITLE_COLOR,
    )
    add_lead(s, (Inches(0.5), Inches(2.1), Inches(12.333), Inches(0.4)),
             "Coverage by country (top):", size=16, color=BODY_COLOR, bold=False)
    add_table(
        s,
        (Inches(2.5), Inches(2.6), Inches(8.333), Inches(3.2)),
        headers=["Country", "Subsidiaries", "Parents present"],
        rows=[
            ["Ireland", "37", "11 of 13"],
            ["Germany", "21", "6"],
            ["France", "17", "7"],
            ["Netherlands", "16", "6"],
            ["Belgium", "10", "8"],
            ["Sweden", "10", "6"],
        ],
        header_size=16, body_size=14,
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(6.3), Inches(12.333), Inches(0.8)),
        [[("Validation:  ", {"bold": True, "size": 16, "color": ACCENT_COLOR}),
          ("100% match against SEC Exhibit 21 disclosures; 13-of-13 companies appear as registered lobbyists.",
           {"size": 16, "color": BODY_COLOR})]],
    )
    add_speaker_notes(s, notes.get(8, ""))
    return s


def slide_9_lobbying(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Independent variable: lobbying")
    add_lead(
        s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
        "IntegrityWatch.eu — 1,452 Big Tech Commissioner meetings",
        size=20, color=TITLE_COLOR,
    )
    add_table(
        s,
        (Inches(0.5), Inches(2.1), Inches(12.333), Inches(3.8)),
        headers=["Company", "Registered entity", "Declared cost (range)", "Meetings"],
        rows=[
            ["Meta", "Meta Platforms Ireland", "≥ €10 M", "273"],
            ["Amazon", "Amazon Europe Core", "€9.0–9.9 M", "206"],
            ["Apple", "Apple Inc.", "€8.0–8.9 M", "163"],
            ["Microsoft", "Microsoft Corp + LinkedIn", "€7.0–7.9 M (+ LinkedIn IE)", "319"],
            ["Alphabet", "Google Ireland", "€5.5–5.9 M", "431"],
            ["ByteDance", "TikTok Technology", "€2.0–2.2 M", "54"],
        ],
        header_size=16, body_size=14,
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(6.2), Inches(12.333), Inches(0.8)),
        [[("Across 3 Commissions:  ", {"bold": True, "size": 15, "color": ACCENT_COLOR}),
          ("Juncker (2014–19), von der Leyen I (2019–24), von der Leyen II (2024–  )",
           {"size": 15, "color": BODY_COLOR})]],
    )
    add_speaker_notes(s, notes.get(9, ""))
    return s


def slide_10_controls(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Controls")
    add_lead(
        s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.6)),
        "Institutional, economic, and legal context",
        size=20, color=TITLE_COLOR,
    )
    add_table(
        s,
        (Inches(0.5), Inches(2.1), Inches(12.333), Inches(3.4)),
        headers=["Variable", "Source", "Coverage"],
        rows=[
            ["GDP per capita (PPS)", "Eurostat", "EU-27 × 2018–2025, complete"],
            ["Population", "Eurostat", "Complete"],
            ["Government effectiveness", "World Bank WGI", "EU-27 × 2018–2024 (only 2025 pending)"],
            ["Legal tradition", "La Porta et al. classification", "Time-invariant"],
            ["EU accession year / duration", "Manual", "Time-invariant"],
        ],
        header_size=15, body_size=13,
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(6.0), Inches(12.333), Inches(1.0)),
        [[("Not yet collected (deferred):  ", {"bold": True, "size": 14, "color": ACCENT_COLOR}),
          ("FRA/EDPB DPA budgets and staffing (PDF extraction); DESI composite score; data centre locations; revolving door (qualitative only).",
           {"size": 14, "color": BODY_COLOR})]],
    )
    add_speaker_notes(s, notes.get(10, ""))
    return s


def slide_11_shows(prs, notes):
    s = blank_slide(prs)
    add_title(s, "What the data already shows")
    add_lead(
        s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.5)),
        "Descriptive patterns (pre-analysis)",
        size=20, color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(1.9), Inches(12.333), Inches(1.8)),
        [
            ("Ireland is a conduit, not a leader.  ",
             "Irish DPC issues 68.0% of EU-27 fine value in just 14 cross-border decisions against 4 multinationals. Domestic IE: €3.3M / 0.1%."),
            ("9 of 13 thesis-sample companies received zero IE-issued fines  ",
             "— H1-consistent pattern (pre-regression); see slide 12 for named H1 / H2."),
            ("Spain generates order-of-magnitude more fines with small values  ",
             "— enforcement intensity depends on how you count."),
        ],
        size=14,
    )
    add_figure(
        s,
        (Inches(0.5), Inches(3.8), Inches(12.333), Inches(3.3)),
        FIG / "enforcement_timeseries_ie_split.png",
        caption="IE split by controller type: cross-border (thesis-sample) vs. domestic",
    )
    add_paragraph_box(
        s, (Inches(0.5), Inches(7.1), Inches(12.333), Inches(0.3)),
        [[("Note:  ", {"bold": True, "size": 11, "color": ACCENT_COLOR}),
          ("Descriptive patterns only. No inferential claims yet.",
           {"size": 11, "italic": True, "color": MUTED_COLOR})]],
    )
    add_speaker_notes(s, notes.get(11, ""))
    return s


def slide_12_methods(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Methods & preliminary results")

    # Two-column layout: left = strategy; right = preliminary finding.
    L_LEFT = Inches(0.5)
    L_WIDTH = Inches(6.333)
    R_LEFT = Inches(7.0)
    R_WIDTH = Inches(5.833)

    # ── Left column: hypotheses, spec, robustness ───────────────
    add_lead(s, (L_LEFT, Inches(1.25), L_WIDTH, Inches(0.35)),
             "Hypotheses (named for this seminar)", size=16, color=TITLE_COLOR)
    add_bullets(
        s,
        (L_LEFT, Inches(1.65), L_WIDTH, Inches(1.25)),
        [
            ("H1 (suppression):  ",
             "β_Presence < 0 — more presence ⇒ weaker enforcement (capture)"),
            ("H2 (scrutiny-concentration, alt.):  ",
             "β_Presence > 0 — more presence ⇒ more enforcement (targets)"),
        ],
        size=13,
    )

    add_lead(s, (L_LEFT, Inches(2.95), L_WIDTH, Inches(0.35)),
             "Primary spec — year FE, cluster-robust SE on country",
             size=14, color=TITLE_COLOR)
    tb, tf = textbox(
        s, (L_LEFT, Inches(3.35), L_WIDTH, Inches(0.75)),
        anchor=MSO_ANCHOR.MIDDLE,
    )
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_run(
        p,
        "log(fine\u208C\u209C+1) = β\u2081·subs\u2098 + β\u2082·hq\u2098 "
        "+ β\u2083·lobby_yr\u209C + β\u2084·meet_yr\u209C + X\u208C\u209C γ + τ\u209C + ε\u208C\u209C",
        size=13, italic=True, color=TITLE_COLOR, font="Cambria Math",
    )
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(3)
    add_run(
        p2,
        "ctry + yr FE kept as sensitivity col. — absorbs time-invariant IVs (entry 20)",
        size=10, italic=True, color=MUTED_COLOR,
    )

    add_lead(s, (L_LEFT, Inches(4.3), L_WIDTH, Inches(0.35)),
             "Robustness ladder (shipped, outputs/preliminary_ols.md)",
             size=14, color=TITLE_COLOR)
    add_bullets(
        s,
        (L_LEFT, Inches(4.7), L_WIDTH, Inches(2.5)),
        [
            ("R1 count DV:  ",
             "NB over Poisson (Pearson χ²/df = 25.5 ⇒ strong over-dispersion)"),
            ("R2 ex IE-CB:  ",
             "drop 14 DPC cross-border fines (= 68% of EU-27 value)"),
            ("R3 lobbying lower-bound:  ",
             "vs midpoint baseline (entry 17)"),
            ("Dynamic interactions (entry 17):  ",
             "3 specs — subs × post-GDPR, subs × post-DMA/DSA, lobbying × EU-HQ. "
             "Backup slide 15, pulled up for Q&A."),
        ],
        size=12,
    )

    # ── Right column: preliminary result ─────────────────────────
    add_lead(s, (R_LEFT, Inches(1.25), R_WIDTH, Inches(0.35)),
             "Preliminary OLS  (N = 189; post-NL-fix, entry 23)",
             size=14, color=ACCENT_COLOR)
    add_table(
        s,
        (R_LEFT, Inches(1.7), R_WIDTH, Inches(2.6)),
        ["IV", "Baseline β", "R2 ex IE-CB β", "Reads as"],
        [
            ["num_bigtech_subsidiaries", "+0.42 ***", "+0.35 ***", "H2"],
            ["hosts_bigtech_hq",         "−5.0 (3.9)", "−5.0 (3.9)", "n.s."],
        ],
        header_size=12,
        body_size=12,
    )

    tb, tf = textbox(
        s, (R_LEFT, Inches(4.45), R_WIDTH, Inches(1.4)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(p, "Single-signal preliminary.  ", size=13, bold=True, color=ACCENT_COLOR)
    add_run(
        p,
        "Subsidiary count points H2 (scrutiny-concentration). HQ indicator "
        "non-significant once NL fines are correctly included (entry 23). "
        "H1 not supported in the main-effect baseline.",
        size=13, color=BODY_COLOR,
    )
    p2 = tf.add_paragraph()
    p2.space_before = Pt(6)
    add_run(
        p2,
        "All three dynamic interactions (slide 15, for Q&A) also point "
        "opposite the H1 direction.",
        size=11, italic=True, color=MUTED_COLOR,
    )

    add_lead(s, (R_LEFT, Inches(6.0), R_WIDTH, Inches(0.35)),
             "Decision-log provenance", size=12, color=TITLE_COLOR)
    tb, tf = textbox(
        s, (R_LEFT, Inches(6.35), R_WIDTH, Inches(0.9)),
        anchor=MSO_ANCHOR.TOP,
    )
    p = tf.paragraphs[0]
    add_run(
        p,
        "Entries 16 · 17 · 20 · 21 · 22 · 23 · 24 — see PROCESS_LOG.md",
        size=10, italic=True, color=MUTED_COLOR,
    )

    add_speaker_notes(s, notes.get(12, ""))
    return s


def slide_13_limits(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Limitations, open questions, next steps")
    # Three columns-ish layout: limits (top), open qs (mid), next (bottom)
    add_lead(s, (Inches(0.5), Inches(1.3), Inches(12.333), Inches(0.4)),
             "Known limitations", size=18, color=TITLE_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(1.75), Inches(12.333), Inches(1.5)),
        [
            ("Lobbying is EU-level, not country-level  ", "— core IV is presence; lobbying is contextual"),
            ("Self-declared lobbying data  ", "— ranges, not exact values; known underreporting"),
            ("Ireland is both sample leader and analytical challenge  ", "— one-stop-shop confounds attribution"),
            ("DMA/DSA enforcement data is thin  ", "— GDPR is the primary DV"),
        ],
        size=13,
    )
    add_lead(s, (Inches(0.5), Inches(3.35), Inches(12.333), Inches(0.4)),
             "Open methodological questions — seeking feedback today",
             size=18, color=ACCENT_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(3.8), Inches(12.333), Inches(2.0)),
        [
            ("1.  WGI 2025 missingness.  ",
             "2025 values pending (27/216 = 12.5%); 2024 now available. Options: drop, forward-fill from 2024, multiple imputation."),
            ("2.  X Corp lobbying after Register withdrawal.  ",
             "Meetings continue; declared costs stop. Options: listwise deletion, impute from Twitter, structural zero with disclosure-refusal dummy."),
        ],
        size=13,
    )
    add_lead(s, (Inches(0.5), Inches(5.85), Inches(12.333), Inches(0.4)),
             "Next steps (priority order)", size=18, color=TITLE_COLOR)
    add_bullets(
        s,
        (Inches(0.5), Inches(6.3), Inches(12.333), Inches(1.1)),
        [
            ("1.  Country-varying lobbying data  ",
             "→ unblocks spec-7 clean identification. HATVP (FR, since 2017) · lobbying.ie (IE) · Lobbyregister (DE, since 2022)"),
            "2.  DPA budget/staffing from FRA/EDPB  →  institutional-capacity control",
            "3.  Analysis notebooks: EDA, baseline, robustness",
            "4.  Scope sensitivity: DMA-only, EU-native comparison, sector decomposition",
        ],
        size=12, indent="",
    )
    add_speaker_notes(s, notes.get(13, ""))
    return s


def slide_14_questions(prs, notes):
    s = blank_slide(prs)
    add_title(s, "Questions")
    tb, tf = textbox(
        s, (Inches(0.5), Inches(2.0), Inches(12.333), Inches(3.5)),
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
        (Inches(0.5), Inches(5.6), Inches(12.333), Inches(1.6)),
        [
            ("Full data pipeline + decision log:  ",
             "github.com/sarahnovotny/research (private); 24 PROCESS_LOG entries"),
            ("Preliminary OLS + dynamic interactions:  ",
             "outputs/preliminary_ols.md"),
            ("Backup slide 15 available  ",
             "for Q&A on dynamic interaction evidence"),
            ("Precursor:  ", "QTA final project on EU consultation framings"),
        ],
        size=15,
    )
    add_speaker_notes(s, notes.get(14, ""))
    return s


def slide_15_backup_interactions(prs, notes):
    """Backup slide — held in reserve for Q&A on dynamic interaction evidence."""
    s = blank_slide(prs)
    add_title(s, "Backup: Dynamic interaction evidence")

    # Subtitle / context
    tb, tf = textbox(
        s, (Inches(0.5), Inches(1.15), Inches(12.333), Inches(0.35)),
        anchor=MSO_ANCHOR.MIDDLE,
    )
    p = tf.paragraphs[0]
    add_run(
        p,
        "Not part of the 15-min talk — reserve for Q&A. Identification: country-varying "
        "IV × year-varying treatment → country × year variation survives year FE. "
        "Cluster-robust SE on country_code.",
        size=12, italic=True, color=MUTED_COLOR,
    )

    # Table: 3 interaction specs
    add_table(
        s,
        (Inches(0.5), Inches(1.7), Inches(12.333), Inches(1.8)),
        ["Spec", "Interaction term", "β (SE)", "p", "Direction under H1"],
        [
            ["5", "subs × post-GDPR (year ≥ 2019)",
             "+0.343 (0.129)", "0.008", "opposite — H1 predicts < 0"],
            ["6", "subs × post-DMA/DSA (year ≥ 2024)",
             "+0.263 (0.096)", "0.006", "opposite — H1 predicts < 0"],
            ["7", "lobbying × hosts_bigtech_hq (IE/LU/NL)",
             "+5.24e-7 (1.83e-7)", "0.004", "opposite — H1 predicts < 0"],
        ],
        header_size=12,
        body_size=12,
    )

    # Reading block
    add_lead(
        s, (Inches(0.5), Inches(3.7), Inches(12.333), Inches(0.35)),
        "Reading", size=16, color=TITLE_COLOR,
    )
    add_bullets(
        s,
        (Inches(0.5), Inches(4.1), Inches(12.333), Inches(1.6)),
        [
            ("Specs 5 + 6:  ",
             "presence-enforcement link amplifies post-treatment. "
             "Pre-GDPR (2018 only) subs β = +0.12 (n.s.); post-GDPR total = +0.47. "
             "Pre-DMA/DSA +0.38***; post-2024 total = +0.64."),
            ("Spec 7:  ",
             "in EU-HQ-host states (IE/LU/NL), each €1 of aggregate EU Big Tech "
             "lobbying → more enforcement than in non-HQ states, not less."),
            ("All three:  ",
             "opposite the H1 (suppression) direction. H1 not supported."),
        ],
        size=12,
    )

    # Caveat block
    add_lead(
        s, (Inches(0.5), Inches(5.8), Inches(12.333), Inches(0.35)),
        "Caveat on spec 7 (methodologically important)",
        size=14, color=ACCENT_COLOR,
    )
    tb, tf = textbox(
        s, (Inches(0.5), Inches(6.15), Inches(12.333), Inches(1.05)),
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
        size=11, color=BODY_COLOR,
    )
    p2 = tf.add_paragraph()
    p2.space_before = Pt(4)
    add_run(
        p2,
        "Spec 5 thin pre-period (2018 only); Spec 6 unbalanced (6 pre, 1 post). "
        "Parallel-trends test + event-study deferred to dissertation.",
        size=10, italic=True, color=MUTED_COLOR,
    )

    add_speaker_notes(s, notes.get(15, ""))
    return s


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────


BUILDERS = [
    slide_1_title,
    slide_2_puzzle,
    slide_3_rq,
    slide_4_why,
    slide_5_design,
    slide_6_scope,
    slide_7_dv,
    slide_8_presence,
    slide_9_lobbying,
    slide_10_controls,
    slide_11_shows,
    slide_12_methods,
    slide_13_limits,
    slide_14_questions,
    slide_15_backup_interactions,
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
    default_out = BASE / "presentations" / "2026-04-17-progress-seminar.pptx"
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(default_out))
    args = ap.parse_args()
    out = build(Path(args.out))
    print(f"Wrote {out} ({out.stat().st_size:,} bytes)")
