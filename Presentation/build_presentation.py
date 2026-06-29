"""Generate FYP Presentation #4 — 19 slides, muted editorial palette.

Colour rules (summary):
- Background is charcoal; panels a hair lighter. No bright accents.
- Bronze replaces yellow gold; burgundy replaces bright maroon.
- No colour blob ever sits behind text — the title area is always on the
  pure background, so there's no contrast clash.
- Figures live inside soft ivory frames so PNG line-art doesn't fight the
  dark surface.

Run:
    python build_presentation.py
"""
from __future__ import annotations

import os
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree


# ─────────────────────────────────────────────────────────────────────────────
# Muted editorial palette
# ─────────────────────────────────────────────────────────────────────────────

CHARCOAL       = RGBColor(0x1A, 0x1E, 0x26)   # page background
SLATE          = RGBColor(0x25, 0x2B, 0x36)   # panel
SLATE_HIGH     = RGBColor(0x2F, 0x36, 0x45)   # elevated panel
SLATE_LINE     = RGBColor(0x3A, 0x42, 0x52)   # dividers / thin borders

BURGUNDY       = RGBColor(0x5A, 0x28, 0x33)   # muted maroon
BURGUNDY_DEEP  = RGBColor(0x3F, 0x1C, 0x24)
BRONZE         = RGBColor(0x9B, 0x86, 0x59)   # muted antique gold
BRONZE_DEEP    = RGBColor(0x76, 0x65, 0x45)
BRONZE_LIGHT   = RGBColor(0xB4, 0xA2, 0x79)

CREAM          = RGBColor(0xE8, 0xDF, 0xCF)   # for key numerics
IVORY          = RGBColor(0xF5, 0xEF, 0xE2)   # figure frame bg
TEXT_PRIMARY   = RGBColor(0xEF, 0xEA, 0xE0)
TEXT_SECONDARY = RGBColor(0xB8, 0xAF, 0xA0)
TEXT_MUTED     = RGBColor(0x7D, 0x74, 0x68)

FONT = "Calibri"

# ─────────────────────────────────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────────────────────────────────

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ASSETS = REPO / "Report" / "assets"
OUT = HERE / "FYP_Presentation_4.pptx"


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def set_bg(slide, rgb: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb


def _set_transparency(shape, pct):
    if pct is None:
        return
    sp = shape.fill.fore_color._xFill
    alpha = int((100 - pct) / 100 * 100000)
    for a in sp.findall(qn("a:alpha")):
        sp.remove(a)
    alpha_el = etree.SubElement(sp, qn("a:alpha"))
    alpha_el.set("val", str(alpha))


def rect(slide, x, y, w, h, *, fill=None, line=None, line_w=0, transparency=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.shadow.inherit = False
    if fill is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
        if transparency is not None:
            _set_transparency(shape, transparency)
    else:
        shape.fill.background()
    if line is not None and line_w > 0:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    else:
        shape.line.fill.background()
    return shape


def text(
    slide, x, y, w, h, s, *,
    size=14, bold=False, color=TEXT_PRIMARY, align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP, letter_spacing=None, line_spacing=1.2,
    italic=False, font=FONT,
):
    tx = slide.shapes.add_textbox(x, y, w, h)
    tf = tx.text_frame
    tf.margin_left = Emu(0); tf.margin_right = Emu(0)
    tf.margin_top = Emu(0); tf.margin_bottom = Emu(0)
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = s
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    if letter_spacing is not None:
        rPr = r._r.get_or_add_rPr()
        rPr.set("spc", str(int(letter_spacing * 100)))
    return tx


def bullets(
    slide, x, y, w, h, items, *,
    size=15, color=TEXT_PRIMARY, marker_color=BRONZE, line_spacing=1.45,
):
    tx = slide.shapes.add_textbox(x, y, w, h)
    tf = tx.text_frame
    tf.margin_left = Emu(0); tf.margin_right = Emu(0)
    tf.margin_top = Emu(0); tf.margin_bottom = Emu(0)
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = line_spacing
        mb = p.add_run()
        mb.text = "—   "
        mb.font.name = FONT
        mb.font.size = Pt(size)
        mb.font.bold = True
        mb.font.color.rgb = marker_color
        tb = p.add_run()
        tb.text = item
        tb.font.name = FONT
        tb.font.size = Pt(size)
        tb.font.color.rgb = color
    return tx


# ─────────────────────────────────────────────────────────────────────────────
# Slide chrome
# ─────────────────────────────────────────────────────────────────────────────

def slide_canvas(prs):
    """Blank slide with charcoal background and a thin top bronze rule."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, CHARCOAL)
    # Thin top rule
    rect(s, 0, 0, Inches(13.33), Emu(15000), fill=BRONZE, line_w=0)
    return s


def chrome(slide, section: str, title: str):
    """Section label (small uppercase bronze) + title (white) + divider."""
    text(slide, Inches(0.7), Inches(0.55), Inches(11), Inches(0.35),
         section.upper(), size=11, bold=True, color=BRONZE, letter_spacing=5)
    text(slide, Inches(0.7), Inches(0.88), Inches(12), Inches(0.9),
         title, size=32, bold=True, color=TEXT_PRIMARY, line_spacing=1.05)
    # Subtle divider
    rect(slide, Inches(0.7), Inches(1.55), Inches(12), Emu(8000),
         fill=SLATE_LINE, line_w=0)


def footer(slide, page: int, total: int):
    """Clean bottom strip — no bright fills, just text and a hairline."""
    rect(slide, Inches(0.7), Inches(7.05), Inches(12), Emu(8000),
         fill=SLATE_LINE, line_w=0)
    text(slide, Inches(0.7), Inches(7.15), Inches(8), Inches(0.3),
         "SMART ATTENDANCE  ·  FYP PRESENTATION 04  ·  GIKI",
         size=9, bold=True, color=TEXT_MUTED, letter_spacing=5)
    text(slide, Inches(11.0), Inches(7.15), Inches(1.6), Inches(0.3),
         f"{page:02d} / {total:02d}",
         size=9, bold=True, color=TEXT_MUTED, align=PP_ALIGN.RIGHT,
         letter_spacing=2)


def card(slide, x, y, w, h, *, accent=BRONZE):
    """Muted panel. Accent shows as a 2-px left stripe."""
    rect(slide, x, y, w, h, fill=SLATE, line=SLATE_LINE, line_w=0.5)
    rect(slide, x, y, Emu(25000), h, fill=accent, line_w=0)


def figure(slide, path: Path, x, y, w, h, *, pad_in=0.12):
    rect(slide, x, y, w, h, fill=IVORY, line=SLATE_LINE, line_w=0.5)
    if path.exists():
        slide.shapes.add_picture(
            str(path),
            x + Inches(pad_in), y + Inches(pad_in),
            w - Inches(pad_in * 2), h - Inches(pad_in * 2),
        )


TOTAL = 19


# ─────────────────────────────────────────────────────────────────────────────
# Slides
# ─────────────────────────────────────────────────────────────────────────────

def s01_title(prs):
    s = slide_canvas(prs)

    # Badge — burgundy pill top-left, cream text
    rect(s, Inches(0.7), Inches(0.8), Inches(2.4), Inches(0.45),
         fill=BURGUNDY, line_w=0)
    text(s, Inches(0.7), Inches(0.86), Inches(2.4), Inches(0.35),
         "PRESENTATION  04", size=11, bold=True, color=CREAM,
         align=PP_ALIGN.CENTER, letter_spacing=6)

    # GIKI logo — top-right, contained inside an ivory tile
    logo = ASSETS / "giki_logo.jpeg"
    if logo.exists():
        rect(s, Inches(11.4), Inches(0.7), Inches(1.25), Inches(1.25),
             fill=IVORY, line=SLATE_LINE, line_w=0.5)
        s.shapes.add_picture(str(logo), Inches(11.47), Inches(0.77),
                             Inches(1.11), Inches(1.11))

    # Title — isolated on the pure charcoal canvas, no shape behind it
    text(s, Inches(0.7), Inches(2.5), Inches(12), Inches(0.55),
         "FINAL YEAR PROJECT  ·  2026",
         size=14, bold=True, color=BRONZE_LIGHT,
         letter_spacing=8, align=PP_ALIGN.CENTER)

    text(s, Inches(0.7), Inches(3.15), Inches(12), Inches(1.25),
         "Smart Attendance System",
         size=54, bold=True, color=TEXT_PRIMARY,
         align=PP_ALIGN.CENTER, line_spacing=1.05)

    text(s, Inches(0.7), Inches(4.3), Inches(12), Inches(0.6),
         "via Facial Image Recognition",
         size=26, bold=False, color=TEXT_SECONDARY,
         align=PP_ALIGN.CENTER, italic=True)

    # Thin bronze accent under the subtitle
    rect(s, Inches(5.92), Inches(5.1), Inches(1.5), Emu(18000),
         fill=BRONZE, line_w=0)

    # Team
    text(s, Inches(0.7), Inches(5.45), Inches(12), Inches(0.4),
         "Hassaan Ahmed   ·   Osaid Khan Afridi   ·   Saad Khan   ·   Najaf",
         size=16, bold=True, color=TEXT_PRIMARY, align=PP_ALIGN.CENTER)
    text(s, Inches(0.7), Inches(5.9), Inches(12), Inches(0.4),
         "Advisor  Dr. Zaiwar Ali       ·       Co-Advisor  Dr. Arbab Abdur Rahim",
         size=13, color=TEXT_SECONDARY, align=PP_ALIGN.CENTER)
    text(s, Inches(0.7), Inches(6.45), Inches(12), Inches(0.4),
         "Ghulam Ishaq Khan Institute of Engineering Sciences & Technology  ·  April 2026",
         size=11, color=TEXT_MUTED, align=PP_ALIGN.CENTER, letter_spacing=3)


def s02_agenda(prs):
    s = slide_canvas(prs)
    chrome(s, "Agenda", "What we'll cover today")
    footer(s, 2, TOTAL)

    agenda = [
        ("01", "Problem & objectives"),
        ("02", "System architecture"),
        ("03", "Recognition pipeline"),
        ("04", "Test methodology & results"),
        ("05", "Troubleshooting highlights"),
        ("06", "Poster & thesis deliverables"),
        ("07", "FEE Open Day demonstration"),
        ("08", "Future work & honest findings"),
    ]
    col_w = 5.9
    row_h = 0.72
    y = 2.1
    for i, (num, label) in enumerate(agenda):
        col = i % 2
        x = 0.7 + col * (col_w + 0.2)
        row_y = y + (i // 2) * row_h
        rect(s, Inches(x), Inches(row_y), Inches(col_w),
             Inches(row_h - 0.1), fill=SLATE, line=SLATE_LINE, line_w=0.5)
        text(s, Inches(x + 0.25), Inches(row_y + 0.08), Inches(0.9),
             Inches(0.5), num, size=18, bold=True, color=BRONZE,
             letter_spacing=3)
        text(s, Inches(x + 1.15), Inches(row_y + 0.1), Inches(col_w - 1.3),
             Inches(0.5), label, size=16, bold=False, color=TEXT_PRIMARY)


def s03_problem(prs):
    s = slide_canvas(prs)
    chrome(s, "Problem", "Why replace manual roll-call at all?")
    footer(s, 3, TOTAL)

    # Left — big headline
    text(s, Inches(0.7), Inches(2.05), Inches(7), Inches(0.5),
         "MANUAL ATTENDANCE COSTS", size=12, bold=True, color=BRONZE,
         letter_spacing=5)
    text(s, Inches(0.7), Inches(2.5), Inches(7), Inches(3.5),
         "Ten minutes of every lecture are lost to roll-call. "
         "Students arriving late are marked absent, classmates answer "
         "for absent friends, and the record a registrar actually sees "
         "is a transcription of a transcription.",
         size=18, color=TEXT_PRIMARY, line_spacing=1.4)

    text(s, Inches(0.7), Inches(5.25), Inches(7), Inches(0.5),
         "ALL WHILE", size=12, bold=True, color=BRONZE, letter_spacing=5)
    text(s, Inches(0.7), Inches(5.65), Inches(7), Inches(1.2),
         "every teacher already carries a phone that can capture the "
         "whole room in a single 12-megapixel frame.",
         size=15, color=TEXT_SECONDARY, italic=True, line_spacing=1.4)

    # Right — three small stats cards
    stats = [
        ("~ 10", "min wasted per lecture"),
        ("~ 4",  "hours lost per course-section per semester"),
        ("75 %", "attendance threshold that runs on noisy data"),
    ]
    y = 2.0
    for value, label in stats:
        card(s, Inches(8.2), Inches(y), Inches(4.4), Inches(1.45),
             accent=BURGUNDY)
        text(s, Inches(8.5), Inches(y + 0.18), Inches(4), Inches(0.8),
             value, size=32, bold=True, color=CREAM)
        text(s, Inches(8.5), Inches(y + 0.85), Inches(4), Inches(0.5),
             label, size=12, color=TEXT_SECONDARY, line_spacing=1.3)
        y += 1.62


def s04_objectives(prs):
    s = slide_canvas(prs)
    chrome(s, "Objectives", "What this project sets out to deliver")
    footer(s, 4, TOTAL)

    items = [
        ("Single-photo or live-camera workflow",
         "Teacher either uploads one classroom photograph or starts a "
         "continuous IMOU IP-camera feed — both share the same backend."),
        ("≥ 90% recognition on unseen classroom photos",
         "Measured against a held-out test set with a reproducible "
         "ground-truth harness (tests/eval_recognition.py)."),
        ("CPU-only deployment target",
         "No GPU required — the institute can host the entire stack on a "
         "commodity Linux server with 4 CPU cores and 8 GB RAM."),
        ("End-to-end automation",
         "Role-based React dashboard, JWT auth, Prisma SQLite, automatic "
         "per-minute tally, free-tier Gmail SMTP notification of students."),
    ]
    y = 2.0
    for title, body in items:
        card(s, Inches(0.7), Inches(y), Inches(12), Inches(1.15),
             accent=BRONZE)
        text(s, Inches(1.0), Inches(y + 0.12), Inches(11.5),
             Inches(0.45), title, size=17, bold=True, color=TEXT_PRIMARY)
        text(s, Inches(1.0), Inches(y + 0.55), Inches(11.5),
             Inches(0.6), body, size=12, color=TEXT_SECONDARY,
             line_spacing=1.35)
        y += 1.25


def s05_architecture(prs):
    s = slide_canvas(prs)
    chrome(s, "System Architecture", "Three tiers, role-based access")
    footer(s, 5, TOTAL)

    tiers = [
        ("FRONTEND",   "React · Vite · TypeScript",
         "JWT-authenticated dashboards for Admin, Teacher and Tester roles."),
        ("BACKEND",    "Node · Express · Prisma",
         "System of record — owns sessions, audit trail, email pipeline."),
        ("AI SERVICE", "Python · FastAPI · TensorFlow",
         "Stateless inference: face detection, quality, embedding, matching."),
    ]
    y = 2.0
    for label, tech, desc in tiers:
        card(s, Inches(0.7), Inches(y), Inches(5.5), Inches(1.4),
             accent=BRONZE)
        text(s, Inches(1.0), Inches(y + 0.15), Inches(5), Inches(0.35),
             label, size=11, bold=True, color=BRONZE, letter_spacing=5)
        text(s, Inches(1.0), Inches(y + 0.5), Inches(5), Inches(0.5),
             tech, size=18, bold=True, color=TEXT_PRIMARY)
        text(s, Inches(1.0), Inches(y + 0.95), Inches(5), Inches(0.45),
             desc, size=11, color=TEXT_SECONDARY, line_spacing=1.3)
        y += 1.55

    # Right — architecture figure
    fig = ASSETS / "fig_architecture.png"
    figure(s, fig, Inches(6.6), Inches(2.0), Inches(6.1), Inches(4.7))


def s06_techstack(prs):
    s = slide_canvas(prs)
    chrome(s, "Technology Stack", "Open-source, institute-hostable, CPU-friendly")
    footer(s, 6, TOTAL)

    groups = [
        ("CLIENT",
         ["React  18", "Vite  7", "TypeScript", "TailwindCSS"]),
        ("SERVER",
         ["Node  18+", "Express", "Prisma  5", "JWT  (15 m / 7 d)"]),
        ("AI / ML",
         ["FastAPI", "TensorFlow  2", "MTCNN  +  RetinaFace", "FaceNet + custom head"]),
        ("DATA + INTEGRATION",
         ["SQLite  (dev.db)", "OpenCV  4", "IMOU  RTSP  (ONVIF)", "Gmail  SMTP  (free)"]),
    ]
    col_w, col_gap = 2.95, 0.2
    y = 2.0
    for i, (label, items) in enumerate(groups):
        x = 0.7 + i * (col_w + col_gap)
        card(s, Inches(x), Inches(y), Inches(col_w), Inches(4.6),
             accent=BRONZE)
        text(s, Inches(x + 0.25), Inches(y + 0.2), Inches(col_w - 0.5),
             Inches(0.35), label, size=11, bold=True, color=BRONZE,
             letter_spacing=5)
        yy = y + 0.65
        for item in items:
            rect(s, Inches(x + 0.25), Inches(yy + 0.17), Emu(120000),
                 Emu(120000), fill=BRONZE, line_w=0)
            text(s, Inches(x + 0.42), Inches(yy), Inches(col_w - 0.5),
                 Inches(0.5), item, size=14, color=TEXT_PRIMARY)
            yy += 0.55


def s07_pipeline_stages(prs):
    s = slide_canvas(prs)
    chrome(s, "Recognition Pipeline",
           "From photograph to named faces in five stages")
    footer(s, 7, TOTAL)

    stages = [
        ("01", "Detect",  "MTCNN primary, RetinaFace fallback"),
        ("02", "Filter",  "FFT sharpness + size + pose"),
        ("03", "Embed",   "FaceNet  →  512-d"),
        ("04", "Project", "Trained head  →  128-d"),
        ("05", "Match",   "L2  +  Hungarian assignment"),
    ]
    card_w = 2.32
    gap = 0.12
    x_start = 0.7
    for i, (num, name, sub) in enumerate(stages):
        x = x_start + i * (card_w + gap)
        card(s, Inches(x), Inches(2.1), Inches(card_w), Inches(2.6),
             accent=BRONZE if i % 2 == 0 else BURGUNDY)
        text(s, Inches(x + 0.2), Inches(2.25), Inches(card_w - 0.4),
             Inches(0.35), num, size=11, bold=True, color=BRONZE,
             letter_spacing=4)
        text(s, Inches(x + 0.2), Inches(2.65), Inches(card_w - 0.4),
             Inches(0.55), name, size=22, bold=True, color=TEXT_PRIMARY)
        text(s, Inches(x + 0.2), Inches(3.3), Inches(card_w - 0.4),
             Inches(1.3), sub, size=11, color=TEXT_SECONDARY,
             line_spacing=1.35)

    # Bottom supporting text
    card(s, Inches(0.7), Inches(4.95), Inches(12), Inches(1.85),
         accent=BRONZE)
    text(s, Inches(1.0), Inches(5.1), Inches(11.5), Inches(0.4),
         "WHY A PROJECTION HEAD", size=11, bold=True, color=BRONZE,
         letter_spacing=5)
    text(s, Inches(1.0), Inches(5.5), Inches(11.5), Inches(1.2),
         "FaceNet was trained on celebrity photographs — different lighting, "
         "different subjects. The 128-d head maps generic embeddings into a "
         "space tuned for our institute's enrolment data, lifting recognition "
         "by several percentage points without retraining the backbone.",
         size=13, color=TEXT_SECONDARY, line_spacing=1.4)


def s08_pipeline_figure(prs):
    s = slide_canvas(prs)
    chrome(s, "Pipeline — In Detail", "Data flow through the AI service")
    footer(s, 8, TOTAL)

    fig = ASSETS / "fig_pipeline.png"
    figure(s, fig, Inches(0.7), Inches(2.0), Inches(8.0), Inches(4.8))

    # Annotation column on the right
    card(s, Inches(9.0), Inches(2.0), Inches(3.7), Inches(4.8),
         accent=BRONZE)
    text(s, Inches(9.25), Inches(2.15), Inches(3.3), Inches(0.35),
         "NOTES", size=11, bold=True, color=BRONZE, letter_spacing=5)
    bullets(
        s, Inches(9.25), Inches(2.55), Inches(3.3), Inches(4.1),
        [
            "Single batched forward pass for all detected faces — no per-face loop.",
            "Tier-1 adaptive threshold is per-student — tight clusters get a tighter floor.",
            "Hungarian assignment resolves many-to-one collisions greedy matching gets wrong.",
            "SVM second opinion confirms or down-weights the primary L2 match.",
        ],
        size=12, marker_color=BRONZE,
    )


def s09_test_setup(prs):
    s = slide_canvas(prs)
    chrome(s, "Test Methodology", "Reproducible ground-truth evaluation")
    footer(s, 9, TOTAL)

    # Setup summary — left
    text(s, Inches(0.7), Inches(2.0), Inches(7), Inches(0.4),
         "EVALUATION SET", size=11, bold=True, color=BRONZE, letter_spacing=5)
    text(s, Inches(0.7), Inches(2.45), Inches(7), Inches(0.7),
         "14 unseen classroom group photos",
         size=26, bold=True, color=TEXT_PRIMARY)
    bullets(
        s, Inches(0.7), Inches(3.25), Inches(7), Inches(2.4),
        [
            "243 faces total across the 14 photos.",
            "113 enrolled students in the match pool — no course filter.",
            "Ground truth seeded from high-confidence matches, manually reviewed.",
            "Match counted correct iff IoU ≥ 0.3 with ground-truth box AND studentId matches.",
        ],
        size=13,
    )
    text(s, Inches(0.7), Inches(5.8), Inches(7), Inches(0.4),
         "HARDWARE", size=11, bold=True, color=BRONZE, letter_spacing=5)
    text(s, Inches(0.7), Inches(6.2), Inches(7), Inches(0.6),
         "CPU-only laptop — no GPU acceleration used during evaluation.",
         size=13, color=TEXT_SECONDARY, line_spacing=1.3)

    # Right — the eval harness info card
    card(s, Inches(8.0), Inches(2.0), Inches(4.7), Inches(4.5),
         accent=BURGUNDY)
    text(s, Inches(8.25), Inches(2.15), Inches(4.2), Inches(0.35),
         "HARNESS", size=11, bold=True, color=BRONZE, letter_spacing=5)
    text(s, Inches(8.25), Inches(2.55), Inches(4.2), Inches(0.55),
         "tests / eval_recognition.py",
         size=16, bold=True, color=TEXT_PRIMARY)
    text(s, Inches(8.25), Inches(3.15), Inches(4.2), Inches(3.0),
         "Any change to the pipeline (threshold tweak, model swap, "
         "detector upgrade) can be measured against the exact same 14 "
         "photos in seconds — producing precision, recall, F1 and mean "
         "per-photo latency.",
         size=12, color=TEXT_SECONDARY, line_spacing=1.45)


def s10_results_kpis(prs):
    s = slide_canvas(prs)
    chrome(s, "Test Results", "What the system actually achieved")
    footer(s, 10, TOTAL)

    tiles = [
        ("94.7 %",  "recognition rate",         "+8.7 pp over baseline"),
        ("11 / 14", "photos at 100 %",          "perfect recognition"),
        ("1.76 s",  "median / photo",           "CPU only"),
        ("0",       "false positives",          "strict margin rule"),
    ]
    x = 0.7
    for value, label, note in tiles:
        card(s, Inches(x), Inches(2.0), Inches(2.95), Inches(2.3),
             accent=BRONZE)
        text(s, Inches(x + 0.25), Inches(2.2), Inches(2.5), Inches(0.9),
             value, size=36, bold=True, color=CREAM)
        text(s, Inches(x + 0.25), Inches(3.15), Inches(2.5), Inches(0.5),
             label, size=13, color=TEXT_SECONDARY)
        text(s, Inches(x + 0.25), Inches(3.65), Inches(2.5), Inches(0.5),
             note, size=10, color=TEXT_MUTED, italic=True, letter_spacing=1)
        x += 3.07

    # Closing sentence
    text(s, Inches(0.7), Inches(4.7), Inches(12), Inches(0.5),
         "FAILURE MODES", size=11, bold=True, color=BRONZE, letter_spacing=5)
    text(s, Inches(0.7), Inches(5.1), Inches(12), Inches(1.8),
         "Remaining errors cluster on small or pose-extreme faces in dense "
         "classroom groups — the teacher-review UI surfaces them as "
         "low-confidence flags for correction before each session is "
         "finalised.",
         size=14, color=TEXT_PRIMARY, line_spacing=1.45)


def s11_tier_impact(prs):
    s = slide_canvas(prs)
    chrome(s, "Baseline → Production",
           "Tier-1 optimisations lifted recognition 8.7 points")
    footer(s, 11, TOTAL)

    fig = ASSETS / "fig_tier_impact.png"
    figure(s, fig, Inches(0.7), Inches(2.0), Inches(7.5), Inches(4.8))

    card(s, Inches(8.5), Inches(2.0), Inches(4.2), Inches(4.8),
         accent=BRONZE)
    text(s, Inches(8.75), Inches(2.15), Inches(3.7), Inches(0.35),
         "THE LIFT", size=11, bold=True, color=BRONZE, letter_spacing=5)
    text(s, Inches(8.75), Inches(2.55), Inches(3.7), Inches(0.65),
         "86.0 %   →   94.7 %",
         size=22, bold=True, color=TEXT_PRIMARY)
    bullets(
        s, Inches(8.75), Inches(3.4), Inches(3.7), Inches(3.3),
        [
            "Batched FaceNet inference",
            "In-memory encoding cache",
            "Hungarian dedup",
            "Adaptive per-student threshold",
            "Multi-frame burst voting (live only)",
        ],
        size=12, marker_color=BRONZE,
    )


def s12_troubleshooting_1(prs):
    s = slide_canvas(prs)
    chrome(s, "Troubleshooting  ·  1 / 2",
           "Incidents that reshaped the architecture")
    footer(s, 12, TOTAL)

    items = [
        ("CLAHE Thread-Safety Hang",
         "The live MJPEG stream froze after ~1 s. A single shared "
         "cv2.CLAHE object was mutating state across the stream, "
         "detection worker, and snapshot threads. Fresh CLAHE per "
         "call — <40 µs cost — removed the contention."),
        ("IMOU LAN Lockdown",
         "Vendor cloud refuses direct LED and alarm control post "
         "device-activation. We swapped the hardware flash for a CLAHE "
         "\u201cvirtual flash\u201d on the Y channel, and moved the 3-second "
         "countdown beep into the browser via the Web Audio API."),
    ]
    y = 2.0
    for title, body in items:
        card(s, Inches(0.7), Inches(y), Inches(12), Inches(2.25),
             accent=BURGUNDY)
        text(s, Inches(1.0), Inches(y + 0.18), Inches(11.5), Inches(0.5),
             title, size=20, bold=True, color=TEXT_PRIMARY)
        text(s, Inches(1.0), Inches(y + 0.8), Inches(11.5), Inches(1.35),
             body, size=13, color=TEXT_SECONDARY, line_spacing=1.5)
        y += 2.4


def s13_troubleshooting_2(prs):
    s = slide_canvas(prs)
    chrome(s, "Troubleshooting  ·  2 / 2",
           "More incidents — and what each taught us")
    footer(s, 13, TOTAL)

    items = [
        ("Port 8000 Zombie Socket",
         "FFmpeg decoder crashed inside an OpenCV worker. taskkill "
         "reported success but Windows kept the socket bound at kernel "
         "level. We moved the AI service to :8001 via an env-driven "
         "AI_SERVICE_PORT — instant recovery without a reboot."),
        ("MTCNN Chair Hallucinations",
         "The detector returned high-confidence boxes on chair backs "
         "and wall patterns. A 0.93 MTCNN confidence floor, a 25-px "
         "min-face-size, and a 15 % min match confidence — all env "
         "gated — halved the false positives."),
    ]
    y = 2.0
    for title, body in items:
        card(s, Inches(0.7), Inches(y), Inches(12), Inches(2.25),
             accent=BRONZE)
        text(s, Inches(1.0), Inches(y + 0.18), Inches(11.5), Inches(0.5),
             title, size=20, bold=True, color=TEXT_PRIMARY)
        text(s, Inches(1.0), Inches(y + 0.8), Inches(11.5), Inches(1.35),
             body, size=13, color=TEXT_SECONDARY, line_spacing=1.5)
        y += 2.4


def s14_poster(prs):
    s = slide_canvas(prs)
    chrome(s, "Deliverable  ·  Poster",
           "Project poster — e-copy for submission")
    footer(s, 14, TOTAL)

    card(s, Inches(0.7), Inches(2.0), Inches(5.5), Inches(4.8),
         accent=BRONZE)
    text(s, Inches(1.0), Inches(2.2), Inches(5), Inches(0.4),
         "FORMAT", size=11, bold=True, color=BRONZE, letter_spacing=5)
    bullets(
        s, Inches(1.0), Inches(2.65), Inches(5), Inches(4),
        [
            "A3 portrait, printed at 300 dpi.",
            "Same palette and typography as this deck — visual continuity.",
            "Architecture, pipeline, accuracy-vs-baseline figures reused.",
            "E-copy PDF submitted with the thesis.",
            "Hard copy displayed at the FEE Open Day booth.",
        ],
        size=13,
    )

    # Right — preview placeholder card
    card(s, Inches(6.4), Inches(2.0), Inches(6.3), Inches(4.8),
         accent=BURGUNDY)
    text(s, Inches(6.7), Inches(2.2), Inches(5.8), Inches(0.4),
         "CONTENT", size=11, bold=True, color=BRONZE, letter_spacing=5)
    bullets(
        s, Inches(6.7), Inches(2.65), Inches(5.8), Inches(4),
        [
            "Project title, team, advisor, GIKI branding.",
            "One-line problem and one-line solution banner.",
            "System architecture diagram (tiers + data flow).",
            "Recognition pipeline (five stages, figure).",
            "Headline result: 94.7% accuracy, 1.76 s latency.",
            "QR to live demo repository.",
        ],
        size=13,
    )


def s15_thesis(prs):
    s = slide_canvas(prs)
    chrome(s, "Deliverable  ·  Final Thesis",
           "FYDP Final Thesis Report — submission-ready")
    footer(s, 15, TOTAL)

    # Left — structure
    card(s, Inches(0.7), Inches(2.0), Inches(5.9), Inches(4.8),
         accent=BRONZE)
    text(s, Inches(1.0), Inches(2.2), Inches(5.4), Inches(0.4),
         "STRUCTURE", size=11, bold=True, color=BRONZE, letter_spacing=5)
    bullets(
        s, Inches(1.0), Inches(2.65), Inches(5.4), Inches(4),
        [
            "Preface · abstract · CEP mapping.",
            "7 chapters: intro, literature, design, pipeline, results, impact, conclusion.",
            "8 appendices: ERD, API, live-camera config, tier matrix, engineering incidents.",
            "36 references covering every technical claim.",
        ],
        size=13,
    )

    # Right — evidence & submission
    card(s, Inches(6.8), Inches(2.0), Inches(5.9), Inches(4.8),
         accent=BURGUNDY)
    text(s, Inches(7.1), Inches(2.2), Inches(5.4), Inches(0.4),
         "EVIDENCE & SUBMISSION", size=11, bold=True, color=BRONZE,
         letter_spacing=5)
    bullets(
        s, Inches(7.1), Inches(2.65), Inches(5.4), Inches(4),
        [
            "All empirical numbers cite tests/eval_recognition.py.",
            "Appendix H logs lived debugging incidents in full — no sanitising.",
            "Honest negative result (semi-hard retrain rollback) preserved in §5.10.",
            "Soft copy to FYP Coordinator; hard copies for supervisory team.",
        ],
        size=13,
    )


def s16_demonstration(prs):
    s = slide_canvas(prs)
    chrome(s, "Demonstration — FEE Open Day",
           "What visitors will see, step by step")
    footer(s, 16, TOTAL)

    steps = [
        ("01", "Enrolment",
         "Register a volunteer through the admin dashboard. Five photos, "
         "augmented 9× each, encodings produced live."),
        ("02", "Live Camera",
         "Ceiling-mounted IMOU over RTSP. Bounding boxes appear at 1 Hz "
         "with the student's name and registration number overlaid."),
        ("03", "Snapshot + Tally",
         "Three-frame burst every minute. A student appearing in ≥ 60 % of "
         "snapshots is marked PRESENT — the dashboard tally updates live."),
        ("04", "Email Notification",
         "Each recognition sends a free-tier Gmail SMTP email to the "
         "student with the annotated snapshot inlined."),
    ]
    y = 2.0
    for num, title, body in steps:
        card(s, Inches(0.7), Inches(y), Inches(7.0), Inches(1.15),
             accent=BRONZE)
        text(s, Inches(1.0), Inches(y + 0.15), Inches(0.9), Inches(0.8),
             num, size=28, bold=True, color=BRONZE, letter_spacing=2)
        text(s, Inches(1.95), Inches(y + 0.12), Inches(5.5), Inches(0.4),
             title, size=17, bold=True, color=TEXT_PRIMARY)
        text(s, Inches(1.95), Inches(y + 0.5), Inches(5.5), Inches(0.6),
             body, size=12, color=TEXT_SECONDARY, line_spacing=1.35)
        y += 1.22

    fig = ASSETS / "fig_live_capture.png"
    figure(s, fig, Inches(8.0), Inches(2.0), Inches(4.7), Inches(4.8))


def s17_future_work(prs):
    s = slide_canvas(prs)
    chrome(s, "Future Work",
           "Three items left for a future iteration")
    footer(s, 17, TOTAL)

    items = [
        ("Knowledge Distillation",
         "Distil FaceNet plus projection head into a 5–10 × smaller student "
         "network — embed directly on a Pi-class device next to the camera."),
        ("StyleGAN Synthetic Enrichment",
         "GAN-invert enrolment photos, apply pose, lighting and age edits, "
         "expand 4 k encodings to 40 k for a future batch-hard retrain."),
        ("Masked-Face Robustness",
         "Add an occlusion classifier and an upper-face projection head "
         "trained on MaskTheFace-augmented enrolment images."),
    ]
    y = 2.0
    for title, body in items:
        card(s, Inches(0.7), Inches(y), Inches(12), Inches(1.45),
             accent=BRONZE)
        text(s, Inches(1.0), Inches(y + 0.15), Inches(11.5), Inches(0.4),
             "TIER 3", size=10, bold=True, color=BRONZE, letter_spacing=5)
        text(s, Inches(1.0), Inches(y + 0.5), Inches(11.5), Inches(0.45),
             title, size=17, bold=True, color=TEXT_PRIMARY)
        text(s, Inches(1.0), Inches(y + 0.95), Inches(11.5), Inches(0.5),
             body, size=12, color=TEXT_SECONDARY, line_spacing=1.4)
        y += 1.58


def s18_honest_result(prs):
    s = slide_canvas(prs)
    chrome(s, "Honest Finding",
           "A negative result, documented rather than hidden")
    footer(s, 18, TOTAL)

    card(s, Inches(0.7), Inches(2.0), Inches(12), Inches(4.8),
         accent=BURGUNDY)

    text(s, Inches(1.0), Inches(2.2), Inches(11.5), Inches(0.4),
         "SEMI-HARD TRIPLET RETRAIN — ROLLED BACK",
         size=11, bold=True, color=BRONZE, letter_spacing=5)

    text(s, Inches(1.0), Inches(2.65), Inches(11.5), Inches(0.7),
         "Training metrics looked excellent",
         size=22, bold=True, color=TEXT_PRIMARY)

    text(s, Inches(1.0), Inches(3.4), Inches(11.5), Inches(1.0),
         "Validation triplet loss saturated to 0.0000 by epoch 10; "
         "inter- to intra-class separation improved by 0.29.",
         size=14, color=TEXT_SECONDARY, line_spacing=1.45)

    rect(s, Inches(1.0), Inches(4.6), Inches(0.8), Emu(15000),
         fill=BRONZE, line_w=0)

    text(s, Inches(1.0), Inches(4.8), Inches(11.5), Inches(0.7),
         "End-to-end accuracy regressed",
         size=22, bold=True, color=CREAM)

    text(s, Inches(1.0), Inches(5.5), Inches(11.5), Inches(1.1),
         "On the held-out 14-photo test set the new head dropped "
         "recognition from 94.7 % to 92.2 %. We rolled it back, preserved "
         "the change as a starting point for a future batch-hard miner, "
         "and reported it in §5.10 of the thesis rather than quietly "
         "discarding it.",
         size=13, color=TEXT_SECONDARY, line_spacing=1.5)


def s19_thanks(prs):
    s = slide_canvas(prs)
    footer(s, 19, TOTAL)

    logo = ASSETS / "giki_logo.jpeg"
    if logo.exists():
        rect(s, Inches(5.92), Inches(1.1), Inches(1.5), Inches(1.5),
             fill=IVORY, line=SLATE_LINE, line_w=0.5)
        s.shapes.add_picture(str(logo), Inches(6.0), Inches(1.18),
                             Inches(1.33), Inches(1.33))

    text(s, Inches(0.7), Inches(3.1), Inches(12), Inches(0.6),
         "THANK YOU",
         size=54, bold=True, color=TEXT_PRIMARY,
         align=PP_ALIGN.CENTER, letter_spacing=12, line_spacing=1.0)

    rect(s, Inches(6.17), Inches(4.05), Inches(1.0), Emu(20000),
         fill=BRONZE, line_w=0)

    text(s, Inches(0.7), Inches(4.3), Inches(12), Inches(0.4),
         "QUESTIONS & DISCUSSION",
         size=13, bold=True, color=BRONZE,
         align=PP_ALIGN.CENTER, letter_spacing=8)

    text(s, Inches(0.7), Inches(5.2), Inches(12), Inches(0.4),
         "Hassaan Ahmed   ·   Osaid Khan Afridi   ·   Saad Khan   ·   Najaf",
         size=15, bold=True, color=TEXT_PRIMARY, align=PP_ALIGN.CENTER)
    text(s, Inches(0.7), Inches(5.65), Inches(12), Inches(0.4),
         "Advisor  Dr. Zaiwar Ali     ·     Co-Advisor  Dr. Arbab Abdur Rahim",
         size=12, color=TEXT_SECONDARY, align=PP_ALIGN.CENTER)
    text(s, Inches(0.7), Inches(6.1), Inches(12), Inches(0.4),
         "GIK Institute of Engineering Sciences & Technology  ·  April 2026",
         size=10, color=TEXT_MUTED, align=PP_ALIGN.CENTER, letter_spacing=3)


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    prs = Presentation()
    prs.slide_width  = Inches(13.33)
    prs.slide_height = Inches(7.5)

    s01_title(prs)
    s02_agenda(prs)
    s03_problem(prs)
    s04_objectives(prs)
    s05_architecture(prs)
    s06_techstack(prs)
    s07_pipeline_stages(prs)
    s08_pipeline_figure(prs)
    s09_test_setup(prs)
    s10_results_kpis(prs)
    s11_tier_impact(prs)
    s12_troubleshooting_1(prs)
    s13_troubleshooting_2(prs)
    s14_poster(prs)
    s15_thesis(prs)
    s16_demonstration(prs)
    s17_future_work(prs)
    s18_honest_result(prs)
    s19_thanks(prs)

    prs.save(OUT)
    print(f"Saved: {OUT}  ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
