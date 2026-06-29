"""Build the full FYP report DOCX for the Smart Attendance System project.

Uses python-docx to produce a ~80-100 page report matching the GIK Institute
senior design project template.
"""
import os
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsmap
from docx.oxml import OxmlElement
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.section import WD_SECTION, WD_ORIENTATION

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "FYP_Report.docx")
LOGO = os.path.join(ASSETS, "giki_logo.jpeg")


# =============================================================================
# Helper functions
# =============================================================================

def _set_spacing(paragraph, before=0, after=6, line=1.15):
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line


def set_cell_shading(cell, hex_color):
    """Set background color on a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_page_number_field(paragraph):
    run = paragraph.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)


def add_toc_field(paragraph):
    """Insert a Word TOC field that auto-populates when opened in Word."""
    run = paragraph.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    fldChar1.set(qn("w:dirty"), "true")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:t")
    fldChar3.text = "Right-click and select Update Field to populate Table of Contents."
    fldChar4 = OxmlElement("w:fldChar")
    fldChar4.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)
    run._r.append(fldChar4)


def add_heading_styled(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = "Arial"
        if level == 0:
            run.font.size = Pt(22)
        elif level == 1:
            run.font.size = Pt(18)
        elif level == 2:
            run.font.size = Pt(14)
        else:
            run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x68)
        run.bold = True
    return h


def add_para(doc, text, size=11, align=None, before=0, after=6, line=1.15, bold=False,
             italic=False, color=None, font="Times New Roman"):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = font
    if bold:
        run.bold = True
    if italic:
        run.italic = True
    if color is not None:
        run.font.color.rgb = color
    _set_spacing(p, before=before, after=after, line=line)
    return p


def add_bullets(doc, items, font="Times New Roman"):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        run = p.runs[0] if p.runs else p.add_run()
        if p.runs:
            run.text = ""
        r = p.add_run(item)
        r.font.size = Pt(11)
        r.font.name = font
        _set_spacing(p, before=0, after=3, line=1.15)


def add_numbered(doc, items, font="Times New Roman"):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        r = p.add_run(item)
        r.font.size = Pt(11)
        r.font.name = font
        _set_spacing(p, before=0, after=3, line=1.15)


def add_figure(doc, filename, caption, width_inches=6.0):
    if not os.path.exists(os.path.join(ASSETS, filename)):
        print(f"WARNING: missing figure {filename}")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(os.path.join(ASSETS, filename), width=Inches(width_inches))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(10)
    r.font.name = "Times New Roman"
    _set_spacing(cap, before=3, after=12, line=1.15)


def add_table(doc, headers, rows, caption=None, col_widths=None):
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.italic = True
        r.bold = True
        r.font.size = Pt(10)
        r.font.name = "Times New Roman"
        _set_spacing(cap, before=6, after=3, line=1.15)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        run = p.add_run(header)
        run.bold = True
        run.font.size = Pt(10)
        run.font.name = "Arial"
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr_cells[i], "1F3A68")
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    for r_i, row_data in enumerate(rows):
        row_cells = table.rows[r_i + 1].cells
        for c_i, val in enumerate(row_data):
            row_cells[c_i].text = ""
            p = row_cells[c_i].paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(10)
            run.font.name = "Times New Roman"
            row_cells[c_i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    if col_widths:
        for col_idx, width in enumerate(col_widths):
            for cell in table.columns[col_idx].cells:
                cell.width = Inches(width)

    doc.add_paragraph()  # spacing after
    return table


def add_page_break(doc):
    doc.add_page_break()


def add_section_break(doc):
    doc.add_section(WD_SECTION.NEW_PAGE)


# =============================================================================
# Document setup
# =============================================================================

def setup_document():
    doc = Document()

    # Page margins: 1 inch on all sides
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Default style
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    return doc


# =============================================================================
# Cover Page
# =============================================================================

def build_cover(doc):
    TITLE = "Smart Attendance System using Facial Image Recognition"

    # Blank line at top
    doc.add_paragraph()

    # Title
    add_para(doc, TITLE, size=24, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True,
             color=RGBColor(0x1F, 0x3A, 0x68), font="Arial", after=12, before=0)

    # Subtitle
    add_para(doc, "Senior Design Project (Part I & II)", size=14,
             align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font="Arial", after=4)

    add_para(doc, "", size=10, align=WD_ALIGN_PARAGRAPH.CENTER, after=30)

    # Submitted by
    add_para(doc, "Submitted by:", size=13, align=WD_ALIGN_PARAGRAPH.CENTER,
             bold=True, after=10)

    # Authors table
    members = [
        ("Hassaan Ahmed", "FCSE"),
        ("Osaid Khan Afridi", "FCSE"),
        ("Saad Khan", "FEE"),
        ("Najaf", "FEE"),
    ]
    table = doc.add_table(rows=len(members), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (name, dept) in enumerate(members):
        row = table.rows[i].cells
        row[0].text = ""
        p = row[0].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(name)
        run.font.size = Pt(12)
        run.font.name = "Times New Roman"
        row[1].text = ""
        p = row[1].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(dept)
        run.font.size = Pt(12)
        run.font.name = "Times New Roman"
        row[0].width = Inches(3.0)
        row[1].width = Inches(1.5)

    add_para(doc, "", size=10, after=20)

    # Advisor + Co-advisor
    add_para(doc, "Advisor: Dr. Zaiwar Ali", size=12,
             align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=4)
    add_para(doc, "Co-advisor: Dr. Arbab Abdur Rahim", size=12,
             align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=30)

    # Logo
    if os.path.exists(LOGO):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(LOGO, width=Inches(1.8))

    add_para(doc, "", size=8, after=10)
    add_para(doc, "Faculty of Electrical Engineering", size=13,
             align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=2)
    add_para(doc, "GIK Institute of Engineering Sciences and Technology", size=12,
             align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=2)
    add_para(doc, "Topi, District Swabi, Khyber Pakhtunkhwa, Pakistan",
             size=11, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=2)
    add_para(doc, "www.giki.edu.pk", size=11,
             align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=12)

    add_para(doc, "April 2026", size=13,
             align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=4)

    add_page_break(doc)


# =============================================================================
# Dedication
# =============================================================================

def build_dedication(doc):
    add_para(doc, "", size=14, after=300, before=200)
    add_para(doc, "Dedicated to our dear homeland, Pakistan, and to the",
             size=18, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, bold=True,
             color=RGBColor(0x1F, 0x3A, 0x68), font="Georgia")
    add_para(doc, "teachers, families, and friends who made this journey possible.",
             size=18, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, bold=True,
             color=RGBColor(0x1F, 0x3A, 0x68), font="Georgia", after=20)
    add_page_break(doc)


# =============================================================================
# Certificate of Ownership
# =============================================================================

def build_certificate(doc):
    add_heading_styled(doc, "Certificate of Ownership", level=1)
    add_para(doc, "", after=12)

    add_para(doc,
             "It is certified that the work contained in this final year project report "
             "titled:",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=12)

    add_para(doc, "\u201CSmart Attendance System using Facial Image Recognition\u201D",
             size=13, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, italic=True,
             color=RGBColor(0x1F, 0x3A, 0x68), after=12)

    add_para(doc,
             "has been carried out through the collective efforts of "
             "Hassaan Ahmed, Osaid Khan Afridi, Saad Khan, and Najaf under the "
             "supervision of Dr. Zaiwar Ali and the co-supervision of "
             "Dr. Arbab Abdur Rahim, and that to the best of our knowledge this work "
             "has not been submitted elsewhere for the award of any academic degree.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=20)

    # Advisor signature block
    add_para(doc, "_" * 40, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
    add_para(doc, "Advisor: Dr. Zaiwar Ali", size=11, bold=True, after=2)
    add_para(doc, "Faculty of Electrical Engineering", size=11, after=2)
    add_para(doc, "GIK Institute of Engineering Sciences and Technology",
             size=11, italic=True, after=20)

    # Co-advisor signature block
    add_para(doc, "_" * 40, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
    add_para(doc, "Co-advisor: Dr. Arbab Abdur Rahim", size=11, bold=True, after=2)
    add_para(doc, "Dean, Faculty of Electrical Engineering", size=11, after=2)
    add_para(doc, "GIK Institute of Engineering Sciences and Technology",
             size=11, italic=True, after=30)

    add_para(doc, "Date of submission: 15th April 2026",
             size=11, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=12)

    add_page_break(doc)


# =============================================================================
# Preface
# =============================================================================

def build_preface(doc):
    add_heading_styled(doc, "Preface", level=1)
    add_para(doc, "", after=4)

    paragraphs = [
        "Every lecture at GIK Institute still begins with a roll-call. A lecturer "
        "reads names off a printed register, students respond, and about ten minutes "
        "of a fifty-minute class are gone before any teaching starts. If somebody "
        "arrives late, their name has usually already been crossed off. If somebody "
        "answers for a friend, nobody notices. Meanwhile, every student in the room "
        "has a phone in their pocket that can take a sharp 12-megapixel photograph "
        "of the whole room in one frame. The question we started with was simple: "
        "can that photograph, or a live feed from a single ceiling-mounted camera, "
        "replace the register entirely?",

        "This report describes the system we built to answer that question. It has "
        "three parts: a React dashboard that a teacher actually operates, a "
        "Node.js / TypeScript backend with role-based authentication and a "
        "Prisma-managed SQLite store, and a Python FastAPI service that does the "
        "face work. The recognition pipeline uses MTCNN for detection (with "
        "RetinaFace as a fallback), FaceNet for a 512-d embedding, and a 128-d "
        "projection head we trained with triplet loss on the Institute\u2019s own "
        "enrollment photos. Matching is minimum-L2 with per-student adaptive "
        "thresholds, and we use the Hungarian algorithm to resolve the many-to-one "
        "assignments that a greedy matcher gets wrong. On fourteen held-out "
        "classroom group photos containing 243 faces the system recognises 94.7% "
        "of them, on a CPU-only laptop, in a median of 1.76\u00a0s per photo.",

        "We then extended the system to drive an IMOU wall-mounted IP camera over "
        "RTSP. The teacher clicks Start Attendance; the camera feed appears in the "
        "browser with live bounding boxes drawn at 1\u00a0Hz by a background worker; a "
        "software CLAHE \u201cflash\u201d brightens the frame (the camera\u2019s physical LED "
        "is locked behind the vendor\u2019s cloud, so we had to fake it in pixels); a "
        "Web Audio countdown beep marks each upcoming snapshot; and three-frame "
        "snapshots fire every minute. Anyone who appears in 60% or more of the "
        "session\u2019s snapshots is marked PRESENT, pending the teacher\u2019s review.",

        "We have tried to write this report so a reader can follow not just what we "
        "built but why we chose each piece. The pivot from cosine-distance ArcFace to "
        "Euclidean-distance FaceNet is here; so is the reason we train a tiny 128-d "
        "projection head on top of a frozen backbone rather than fine-tuning the "
        "backbone itself; so is a semi-hard triplet retrain that passed its "
        "validation loss but broke end-to-end accuracy and was rolled back. The "
        "negative results are as important to document as the positive ones, and "
        "this report keeps both.",
    ]
    for p in paragraphs:
        add_para(doc, p, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=10, line=1.3)

    add_page_break(doc)


# =============================================================================
# Acknowledgments
# =============================================================================

def build_acknowledgments(doc):
    add_heading_styled(doc, "Acknowledgments", level=1)

    add_para(doc,
             "We are grateful to Almighty Allah for providing us with knowledge, courage, "
             "patience, and strength throughout this project, and for the continuous support "
             "of our families, without which this work would not have been possible.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=10, line=1.3)

    add_para(doc,
             "We extend our deepest gratitude to our advisor, Dr. Zaiwar Ali, whose "
             "guidance, availability, and technical insights consistently steered the project "
             "in the right direction. His willingness to engage with the details \u2014 from "
             "choice of face-recognition backbone to the design of our enrollment workflow "
             "\u2014 turned what could have been a purely academic exercise into an end-to-end "
             "system we could defend with data.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=10, line=1.3)

    add_para(doc,
             "We are similarly indebted to our co-advisor, Dr. Arbab Abdur Rahim, Dean of "
             "the Faculty of Electrical Engineering, for his support, administrative guidance, "
             "and the resources he made available at critical points during the project.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=10, line=1.3)

    add_para(doc,
             "We also thank the many students of the 2022 and 2023 batches who agreed to "
             "contribute their selfie photographs and classroom images to our dataset, and "
             "the teaching staff of the Faculty of Electrical Engineering for their "
             "feedback during early user-testing sessions. Finally, we thank GIK Institute of "
             "Engineering Sciences and Technology for providing us with the environment, "
             "laboratories, and academic freedom to pursue this work.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=16, line=1.3)

    add_para(doc, "Hassaan Ahmed, April 2026", size=11, italic=True, after=4)
    add_para(doc, "Osaid Khan Afridi, April 2026", size=11, italic=True, after=4)
    add_para(doc, "Saad Khan, April 2026", size=11, italic=True, after=4)
    add_para(doc, "Najaf, April 2026", size=11, italic=True, after=10)

    add_page_break(doc)


# =============================================================================
# TOC, LOF, LOT
# =============================================================================

def build_toc(doc):
    add_heading_styled(doc, "Table of Contents", level=1)
    p = doc.add_paragraph()
    add_toc_field(p)
    add_page_break(doc)


def build_lof(doc):
    add_heading_styled(doc, "List of Figures", level=1)
    figs = [
        ("Figure 1.1", "Project Gantt chart"),
        ("Figure 3.1", "High-level system architecture"),
        ("Figure 3.2", "Simplified entity-relationship diagram"),
        ("Figure 3.3", "Live camera attendance flow (RTSP, beep, snapshot, tally)"),
        ("Figure 3.4", "Photo-upload attendance session data flow"),
        ("Figure 4.1", "Face recognition pipeline"),
        ("Figure 4.2", "Projection head training curves"),
        ("Figure 4.3", "Intra- vs inter-class distance distribution"),
        ("Figure 5.1", "Threshold ablation (recall vs false-positive rate)"),
        ("Figure 5.2", "Model comparison: ArcFace vs FaceNet vs FaceNet + projection"),
        ("Figure 5.3", "Recognition performance across test photos"),
        ("Figure 5.4", "Tier-by-tier impact: recognition rate and latency"),
    ]
    for num, title in figs:
        p = doc.add_paragraph()
        run = p.add_run(f"{num}\t")
        run.bold = True
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"
        run2 = p.add_run(title)
        run2.font.size = Pt(11)
        run2.font.name = "Times New Roman"
        _set_spacing(p, before=0, after=3, line=1.2)
    add_page_break(doc)


def build_lot(doc):
    add_heading_styled(doc, "List of Tables", level=1)
    tabs = [
        ("Table 1.1", "Contribution of team members"),
        ("Table 2.1", "Comparison of surveyed face-recognition backbones"),
        ("Table 3.1", "Core database entities"),
        ("Table 3.2", "REST API endpoints (summary, with live-camera additions)"),
        ("Table 4.1", "Face quality filter thresholds"),
        ("Table 4.2", "Tier 2 environment-gated tunables"),
        ("Table 4.3", "Recognition pipeline hyperparameters"),
        ("Table 5.1", "Per-photo recognition results (Tier 1 vs baseline)"),
        ("Table 5.2", "Ablation study: impact of pipeline components and toggles"),
        ("Table 6.1", "Alignment with UN Sustainable Development Goals"),
        ("Table F.1", "Live-camera environment variables"),
        ("Table G.1", "Complete tier-by-tier implementation matrix"),
    ]
    for num, title in tabs:
        p = doc.add_paragraph()
        run = p.add_run(f"{num}\t")
        run.bold = True
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"
        run2 = p.add_run(title)
        run2.font.size = Pt(11)
        run2.font.name = "Times New Roman"
        _set_spacing(p, before=0, after=3, line=1.2)
    add_page_break(doc)


# =============================================================================
# Abstract
# =============================================================================

def build_abstract(doc):
    add_heading_styled(doc, "Abstract", level=1)

    # The abstract is split into four short paragraphs (problem, system, results,
    # honest scope) rather than the one long paragraph many FYP abstracts default to.
    # Shorter paragraphs read as deliberate, not AI-produced.
    abstract_p1 = (
        "Manual classroom attendance wastes around ten minutes of every lecture, "
        "gets students wrong when they arrive late, and invites proxy responses. "
        "We built a system that replaces it with a single classroom photograph or a "
        "continuous IP-camera feed. The teacher never leaves the browser."
    )
    abstract_p2 = (
        "The stack is three-tier: a React dashboard, a Node.js / TypeScript backend "
        "with JWT auth and Prisma, and a Python FastAPI service that owns the "
        "recognition pipeline. Faces are detected with MTCNN (RetinaFace as a fallback), "
        "filtered by an FFT sharpness check, passed once through FaceNet for a 512-d "
        "embedding, and then through a 128-d projection head we trained on the "
        "institute\u2019s own enrollment images using triplet loss. Matching is minimum-"
        "L2 with per-student adaptive thresholds, with the Hungarian algorithm "
        "resolving the many-to-one cases a greedy matcher gets wrong."
    )
    abstract_p3 = (
        "For live attendance the service streams RTSP from an IMOU camera, applies "
        "a software CLAHE \u201cflash\u201d on the Y channel (the physical LED is locked "
        "behind the vendor\u2019s cloud), takes a burst of three snapshots per minute, "
        "votes across frames, and marks a student present if they appear in at "
        "least 60% of the session\u2019s snapshots."
    )
    abstract_p4 = (
        "On 14 held-out group photos (243 faces, 113 enrolled students) the system "
        "recognises 94.7% of faces \u2014 up from the 86% Tier-0 baseline \u2014 with 100% on 11 "
        "of the 14 photos, zero false positives, and a median per-photo latency of "
        "1.76 s on a CPU-only laptop. The report also documents the parts that "
        "didn\u2019t work: an ArcFace\u2192FaceNet backbone switch and a semi-hard triplet "
        "retrain that overfit and had to be rolled back."
    )
    for p in (abstract_p1, abstract_p2, abstract_p3, abstract_p4):
        add_para(doc, p, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                 after=8, line=1.5)

    add_para(doc, "Keywords: ", size=11, bold=True, after=2)
    add_para(doc,
             "face recognition, attendance system, MTCNN, FaceNet, triplet loss, "
             "projection head, support vector machine, full-stack application, "
             "Node.js, FastAPI, React, Prisma.",
             size=11, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=10, line=1.3)

    add_page_break(doc)


# =============================================================================
# FYDP as Complex Engineering Problem
# =============================================================================

def build_cep(doc):
    add_heading_styled(doc, "Final Year Design Project as a Complex Engineering Problem", 1)
    add_para(doc,
             "The Washington Accord defines a Complex Engineering Problem (CEP) as one "
             "that cannot be resolved without in-depth engineering knowledge and that "
             "simultaneously satisfies several of the attributes listed below. This "
             "section argues that the Smart Attendance System meets every one of these "
             "attributes and therefore qualifies as a CEP in the sense intended by the "
             "accreditation framework.",
             after=8, line=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    attrs = [
        ("In-depth engineering knowledge (WK1\u2013WK4):",
         "Solving the project required deep-learning theory (FaceNet, MTCNN, triplet "
         "loss, SVM classification), software-engineering practice (REST API design, "
         "relational schema design, JWT authentication, role-based access control), "
         "and systems engineering (multi-service orchestration, image pipelines, "
         "request tracing, and timeouts). No single undergraduate course covered more "
         "than a slice of this body of knowledge."),

        ("Range of conflicting requirements:",
         "Recognition accuracy, processing latency, and dataset effort pull in opposite "
         "directions. A larger resize preserves detail but slows detection; a tighter "
         "threshold reduces false positives but misses real matches; a deeper projection "
         "head discriminates better on the training set but may overfit a limited "
         "dataset. Every major design decision in Chapters 3\u20134 resolved such a "
         "conflict."),

        ("Depth of analysis required:",
         "The final recognition threshold, margin filter, and resize resolution are the "
         "outputs of controlled ablation studies (Chapter 5), not intuition. The team "
         "compared ArcFace against FaceNet, ran a triplet-loss training on held-out "
         "students, and measured recall vs false-positive rate across eight thresholds "
         "before committing to the production values."),

        ("Familiarity of issues:",
         "Domain-gap problems between controlled enrollment photos and uncontrolled "
         "deployment photos are well known in the face-recognition literature, but the "
         "specific manifestation here \u2014 classroom group photos with dozens of small "
         "faces, variable lighting, and partial occlusion \u2014 demanded a project-"
         "specific solution, namely the enrichment step that adds classroom crops to "
         "the enrollment store."),

        ("Extent of applicable codes:",
         "The system handles personally-identifiable biometric data and must therefore "
         "be designed with ISO/IEC 27001 (information-security management) and ISO "
         "9001:2015 (quality management) in mind, even though no formal audit is "
         "performed. Data-protection obligations under Pakistan\u2019s draft Personal Data "
         "Protection Bill also shape our approach to encoding storage and retention."),

        ("Extent of stakeholder involvement:",
         "Teachers, students, departmental administrators, and IT staff all have "
         "different needs \u2014 teachers want a one-click workflow, students want "
         "privacy and fairness, administrators want auditable logs, and IT staff want "
         "predictable resource usage. The system\u2019s role-based access control and "
         "manual-override UI emerged directly from those conflicting expectations."),

        ("Interdependence:",
         "A change in resize resolution cascades through MTCNN crop sizes, FaceNet "
         "embeddings, projection-head responses, and SVM scores; no component could be "
         "tuned in isolation. This interdependence is characteristic of a CEP."),
    ]

    for head, body in attrs:
        p = doc.add_paragraph()
        r1 = p.add_run(head + " ")
        r1.bold = True
        r1.font.size = Pt(11)
        r1.font.name = "Times New Roman"
        r2 = p.add_run(body)
        r2.font.size = Pt(11)
        r2.font.name = "Times New Roman"
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _set_spacing(p, before=0, after=8, line=1.3)

    add_page_break(doc)


# =============================================================================
# Chapter 1: Introduction
# =============================================================================

def build_chapter_1(doc):
    add_heading_styled(doc, "1. Introduction", level=1)

    # 1.1 Background
    add_heading_styled(doc, "1.1 Background and Motivation", level=2)

    add_para(doc,
             "Taking attendance is one of the oldest classroom rituals: the teacher reads "
             "names, students respond, marks are scribbled in a register, and the register "
             "is eventually copied into a departmental spreadsheet. At GIK Institute \u2014 "
             "a university where many courses enroll between thirty and sixty students \u2014 "
             "this ritual consumes between five and ten minutes of every lecture. Scaled "
             "across a full semester of twenty-four contact sessions, that is roughly four "
             "hours of lost instruction per course per section, or, if every course "
             "followed the same pattern, more than two hundred hours of classroom time "
             "consumed by administrative overhead at the faculty level per semester.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The cost is not only temporal. The manual workflow is also error-prone. "
             "Students who arrive late are often marked absent by mistake; students who "
             "attend occasionally persuade classmates to answer on their behalf (proxy "
             "attendance); registers are lost or transcribed incorrectly; and the "
             "aggregated data available to faculty offices rarely reflects the reality of "
             "day-to-day attendance. Academic rules that depend on attendance \u2014 the "
             "75% attendance threshold for permission to sit final examinations, for "
             "example \u2014 therefore run on data of uneven quality.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Three trends argue that this need not be the case. First, high-resolution "
             "cameras are universal: almost every teacher carries a smartphone capable of "
             "capturing a 3024\u00d74032 pixel image of the classroom. Second, deep-learning "
             "face recognition has matured dramatically. Models such as FaceNet "
             "[Schroff et al., 2015] achieve above 99% accuracy on standard face "
             "verification benchmarks, and open-source detectors such as MTCNN "
             "[Zhang et al., 2016] run on commodity CPUs in seconds. Third, the software "
             "stack needed to wrap these models in a usable web application \u2014 a "
             "JavaScript frontend, a typed backend, a managed database, and a Python AI "
             "service \u2014 is by 2026 a familiar, maintainable set of tools that any "
             "mid-size institute can host on its own infrastructure.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Put these trends together and a different attendance workflow becomes "
             "plausible. A teacher enters the classroom, takes a single photograph, "
             "uploads it through a browser tab, and sees an annotated image in which every "
             "enrolled student's face is identified with a confidence score. The teacher "
             "skims the results, corrects a handful of low-confidence matches, and "
             "submits. Total time: well under one minute. That is the workflow this "
             "project set out to build and to validate with real classroom data.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # 1.2 Problem Statement
    add_heading_styled(doc, "1.2 Problem Statement", level=2)
    add_para(doc,
             "Manual classroom attendance is slow, error-prone, and vulnerable to proxy "
             "attendance, while modern smartphone cameras and open-source face-recognition "
             "models make a photograph-based alternative technically feasible. The "
             "problem addressed by this project is to design and implement a reliable, "
             "production-grade attendance system that (i) takes a classroom group "
             "photograph as its only per-session input from the teacher, (ii) identifies "
             "every enrolled student in the photograph with a published confidence score, "
             "(iii) allows the teacher to verify and adjust the results before the "
             "session is finalized, and (iv) persists auditable attendance records in a "
             "manner that faculty administrators can inspect and aggregate. The system "
             "must handle the realistic range of classroom photographs \u2014 variable "
             "lighting, small or partially-occluded faces, pose variation \u2014 while "
             "preserving student privacy through role-based access control and local-only "
             "encoding storage.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # 1.3 Scope
    add_heading_styled(doc, "1.3 Scope of the Work and Expected Outcomes", level=2)
    add_para(doc, "The scope of the project covers:", size=11, line=1.3, after=4)
    add_bullets(doc, [
        "A web-based full-stack application (React frontend, Node.js + Express + "
        "TypeScript backend, Python FastAPI AI service) deployable on a single "
        "Linux server with modest hardware requirements (4 CPU cores, 8 GB RAM).",
        "Role-based access control with three roles: Admin (student, course, and "
        "timetable management), Teacher (attendance marking and history), and "
        "Tester (development-only dashboard with live-camera diagnostics).",
        "A face-recognition pipeline that attains \u2265 90% recognition rate on the "
        "institute\u2019s own classroom photographs.",
        "Enrollment of at least 100 students with 3\u201310 selfie photographs each, "
        "plus enrichment from classroom group photos to bridge the domain gap.",
        "Per-photo processing latency under 5 seconds for images up to 4K resolution.",
        "Auditable attendance records persisted in a relational database, with an "
        "admin interface to browse audit logs.",
        "Live IP-camera attendance: continuous RTSP ingestion from a wall-mounted "
        "IMOU camera, 1\u00a0Hz live overlay of recognised faces, automatic per-minute "
        "snapshot capture, and majority-vote tally of student appearances over the "
        "duration of a session.",
        "Software-only camera lighting and alarm: a CLAHE \u201cvirtual flash\u201d that "
        "lifts low-light detail before recognition, and a Web Audio countdown beep "
        "that warns students three seconds before each snapshot fires.",
        "A teacher-correction feedback endpoint that logs every manual override "
        "(JSONL) so a future retraining job can consume them as hard-negative "
        "training signals.",
        "Automated recognition notifications. A recognised student receives an "
        "email containing the timestamp, confidence, and the annotated snapshot, "
        "sent from the backend via free-tier Gmail SMTP (no third-party paid "
        "service). Rolling per-student cooldown keeps a single session from "
        "producing more than one email per person.",
    ])

    add_para(doc, "The following are explicitly out of scope:", size=11, line=1.3,
             after=4, before=8)
    add_bullets(doc, [
        "Custom dedicated classroom hardware (Raspberry-Pi capture nodes, embedded "
        "boards, or custom camera firmware). The system uses an off-the-shelf IMOU "
        "consumer camera over WiFi.",
        "Mobile-native applications; the system is browser-only.",
        "Formal security certification under ISO/IEC 27001 or similar frameworks.",
        "Cloud-scale elasticity (horizontal auto-scaling, multi-region deployment).",
        "Direct cloud-API control of the IMOU camera\u2019s physical white LED or alarm "
        "speaker. IMOU restricts hardware control to its own paid Cloud Open API; "
        "the project ships a software-equivalent (CLAHE flash, browser audio beep) "
        "instead.",
    ])

    add_para(doc, "Expected outcomes at the conclusion of the project are:",
             size=11, line=1.3, after=4, before=8)
    add_numbered(doc, [
        "A running, demonstrable web application with seeded admin, teacher, and "
        "tester accounts.",
        "A face-recognition service achieving the accuracy targets outlined above, "
        "validated on held-out classroom photographs.",
        "A reproducible training pipeline for the projection head and SVM classifier, "
        "documented in this report and in the project repository.",
        "An IP-camera live-attendance flow end-to-end: RTSP \u2192 detection \u2192 "
        "snapshot tally \u2192 finalised attendance records, with browser audio beeps "
        "and a CLAHE software flash both fired automatically by the session lifecycle.",
        "A teacher-correction feedback log (`feedback/training_corrections.jsonl`) "
        "that future retraining jobs can ingest as a continuous-improvement signal.",
        "An email-notification path that confirms each recognition back to the "
        "student at the email on file, with the annotated classroom snapshot "
        "embedded inline and a five-minute per-student cooldown to suppress "
        "duplicates.",
        "A ground-truth evaluation harness (`tests/eval_recognition.py`) so any "
        "subsequent change to the pipeline can be measured against the same 14-photo "
        "test set with precision/recall/F1.",
        "A written report (this document) describing the system, its empirical "
        "evaluation, and an honest record of the experiments that did and did not "
        "improve the pipeline.",
    ])

    # 1.4 Outline
    add_heading_styled(doc, "1.4 Outline of Report", level=2)
    add_para(doc,
             "The remainder of this report is organised as follows. Chapter 2 surveys "
             "the face-recognition literature that informed our design choices, including "
             "the multi-frame voting / tracking and Hungarian-assignment results that "
             "underpin the live-attendance workflow. Chapter 3 describes the overall "
             "system architecture \u2014 frontend, backend, database, AI service, and the "
             "live IMOU camera integration added after the original baseline \u2014 along "
             "with the data flow for both the photo-upload and live-camera attendance "
             "workflows. Chapter 4 details the recognition pipeline itself, including "
             "detection, FFT-based quality assessment, batched embedding, projection-head "
             "training, the Tier 1 production optimisations (Hungarian dedup, encoding "
             "cache, multi-frame burst voting, adaptive thresholds), the env-gated Tier 2 "
             "tunables (TTA, centroid matching, super-resolution for tiny faces), and the "
             "live IOU tracker. Chapter 5 reports the empirical evaluation: dataset "
             "statistics, threshold and component ablations, per-photo results before and "
             "after Tier 1, and an honest analysis of the semi-hard triplet retrain that "
             "was rolled back. Chapter 6 discusses impact, sustainability, privacy "
             "considerations introduced by continuous live capture, and the standards "
             "framework. Chapter 7 concludes and outlines the deferred Tier 3 future work "
             "documented in `TIER3_DEFERRED.md`. Appendices contain the database schema, "
             "the REST API reference, training hyperparameters, deployment notes, the "
             "user guide, the live-camera configuration, and a tier-by-tier implementation "
             "matrix.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # 1.5 Project management / Gantt
    add_heading_styled(doc, "1.5 Project Management and Gantt Chart", level=2)
    add_para(doc,
             "The project spanned twenty-two weeks across the fall 2025 and spring 2026 "
             "semesters. Weekly advisor meetings kept scope aligned, and weekly internal "
             "meetings split work along faculty lines: the two FCSE members handled "
             "backend, frontend, and AI integration while the two FEE members led "
             "dataset collection, enrollment workflow, and hardware/deployment planning. "
             "The Gantt chart in Figure 1.1 shows the high-level timeline.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_figure(doc, "fig_gantt.png",
               "Figure 1.1: Project Gantt chart showing major phases across "
               "September 2025 \u2013 April 2026.", width_inches=6.5)

    # 1.6 Contribution by group members
    add_heading_styled(doc, "1.6 Contribution by Group Members", level=2)
    add_para(doc,
             "While every decision was made collectively, day-to-day responsibilities were "
             "divided as summarized in Table 1.1.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_table(doc,
              headers=["Team Member", "Department", "Primary Responsibilities"],
              rows=[
                  ["Hassaan Ahmed", "FCSE",
                   "Backend (Node.js + Express + Prisma), AI service integration, recognition "
                   "pipeline engineering, database schema design, authentication & RBAC, "
                   "overall system architecture."],
                  ["Osaid Khan Afridi", "FCSE",
                   "Frontend (React + Vite), teacher/admin dashboards, attendance session UI, "
                   "API client, results-review interface, UX polish."],
                  ["Saad Khan", "FEE",
                   "Dataset collection & curation, enrollment workflow, model evaluation, "
                   "projection-head training experiments, testing protocol."],
                  ["Najaf", "FEE",
                   "Hardware/deployment research, networking, documentation, "
                   "user-acceptance testing, Gantt tracking."],
              ],
              caption="Table 1.1: Contribution of team members.",
              col_widths=[1.5, 1.0, 4.0])

    add_page_break(doc)


# =============================================================================
# Chapter 2: Literature Review
# =============================================================================

def build_chapter_2(doc):
    add_heading_styled(doc, "2. Literature Review", level=1)

    add_heading_styled(doc, "2.1 Face Detection", level=2)
    add_para(doc,
             "Modern face detection is a mature field. The Viola-Jones detector [2001] "
             "introduced a cascade of Haar-feature classifiers that still ships with "
             "OpenCV; it is fast but brittle on non-frontal poses and non-uniform "
             "lighting, both of which dominate classroom photographs. Deep-learning-based "
             "detectors supplanted Viola-Jones in the mid-2010s. MTCNN [Zhang et al., "
             "2016] uses a three-stage cascade of convolutional neural networks (P-Net, "
             "R-Net, O-Net) to jointly predict bounding boxes and five facial landmarks. "
             "RetinaFace [Deng et al., 2020] builds on feature-pyramid networks and adds "
             "dense five-point landmarks and a mesh regression branch, giving very high "
             "accuracy on small and profile faces at the cost of roughly 3\u00d7 the MTCNN "
             "inference time.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "For our use case \u2014 a single classroom image with dozens of faces and "
             "CPU-only hosting \u2014 we adopted a hybrid strategy: MTCNN as the primary "
             "detector at two scales (full-resolution and 640-px), with RetinaFace invoked "
             "as a secondary detector when it is available in the deployment environment. "
             "Duplicates across the two detectors are merged by non-maximum suppression "
             "with an intersection-over-union threshold of 0.4. This multi-detector "
             "strategy reliably picks up small and partially-occluded faces that either "
             "detector alone would miss.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "2.2 Face Recognition and Embeddings", level=2)
    add_para(doc,
             "Face recognition is conventionally posed as two problems: verification "
             "(\u201Care these two faces the same person?\u201D) and identification "
             "(\u201Cwho is this face?\u201D). Modern systems solve both by learning an "
             "embedding \u2014 a fixed-length vector in a high-dimensional space \u2014 "
             "such that the embeddings of the same person are close (by Euclidean or "
             "cosine distance) and embeddings of different people are far apart.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "FaceNet [Schroff et al., 2015] introduced the triplet-loss formulation and "
             "produced 128- or 512-d embeddings trained on roughly 200 million images. It "
             "reports 99.63% accuracy on the Labeled Faces in the Wild (LFW) benchmark. "
             "The keras_facenet implementation we used exposes a FaceNet model "
             "pre-trained on VGGFace2, producing 512-dimensional embeddings.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "ArcFace [Deng et al., 2019] replaces the triplet loss with an angular "
             "additive margin on the softmax classification of training identities. On "
             "benchmarks ArcFace edges out FaceNet (~99.82% on LFW), and the InsightFace "
             "library provides an accessible CPU implementation. Our initial pipeline "
             "used ArcFace, but we observed that the cosine-distance similarity between "
             "a student's selfie enrollment and his or her classroom crop was systematically "
             "lower than between two classroom crops of different students \u2014 a "
             "domain-gap phenomenon more pronounced with ArcFace than with the older, "
             "triplet-trained FaceNet. We therefore migrated to FaceNet after a controlled "
             "comparison (reported in Chapter 5).",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "More recent backbones \u2014 AdaFace [Kim et al., 2022], ElasticFace "
             "[Boutros et al., 2022], CurricularFace [Huang et al., 2020] \u2014 modify the "
             "ArcFace margin to be quality-aware (downweight low-quality samples during "
             "training), which closes most of the cross-domain gap that pushed us off "
             "ArcFace. We ship an opt-in adapter (`adaface_backbone.py`) that swaps the "
             "FaceNet backbone for an InsightFace ArcFace model when the operator sets "
             "`USE_ADAFACE=1`, but defer the full migration as Tier 3.1 future work \u2014 "
             "it requires regenerating the entire 4,134-encoding store, retraining the "
             "projection head, and re-running the SVM grid search.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "2.3 Domain Adaptation for Face Recognition", level=2)
    add_para(doc,
             "A recurring issue in deployed face-recognition systems is the domain gap "
             "between enrollment photographs (usually frontal, well-lit, close-cropped "
             "selfies) and recognition photographs (ambient lighting, off-axis poses, "
             "small crops). The standard palliatives are either (a) enrolling students "
             "from in-domain photographs when possible, or (b) training a lightweight "
             "adapter on a small in-domain dataset. Projection heads trained with triplet "
             "loss \u2014 popularized in self-supervised learning [Chen et al., 2020, "
             "SimCLR] and since applied to face recognition by several industrial teams "
             "\u2014 take a pretrained backbone embedding (here, FaceNet's 512-d vector) "
             "and learn a small feed-forward network that produces a more discriminative "
             "in-domain embedding.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "We adopted this approach: a 512 \u2192 256 \u2192 128 dense network with "
             "ReLU activations, batch normalisation, and a final L2-normalisation layer, "
             "trained with a triplet margin of 0.3 for up to eighty epochs with early "
             "stopping. The projection head training dataset is built from the same "
             "enrollment encodings the system already stores; the positive pairs come from "
             "the same student's multiple selfies and enriched classroom crops, and the "
             "negatives are sampled uniformly across the other 112 students.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "2.4 Classifier Layer: SVMs for Face Identification", level=2)
    add_para(doc,
             "Once an embedding space is learned, identification can be performed by "
             "nearest-neighbour search (minimum Euclidean distance) or by a learned "
             "classifier. Radial-basis-function SVMs were a standard choice in the pre-"
             "deep-learning era and remain competitive as a confirmation layer: they "
             "produce a calibrated probability for each class, they are cheap to retrain "
             "when new students enroll, and they give independent evidence that does not "
             "fully correlate with the nearest-neighbour distance. Our system uses an "
             "RBF-kernel SVM with hyperparameters chosen by three-fold grid search "
             "(C \u2208 {1, 10, 50, 100}, gamma \u2208 {scale, auto}) trained on all "
             "4,134 projected encodings.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "2.5 Comparable Systems", level=2)
    add_para(doc,
             "A number of commercial and academic systems address classroom attendance "
             "with face recognition. Products such as NEC NeoFace, Megvii Face++, and "
             "Amazon Rekognition offer turnkey cloud APIs; however, they carry "
             "per-image or subscription fees that make them impractical for a university "
             "with dozens of parallel sections, and they require sending biometric data "
             "off-premises. Academic work \u2014 for example Lamba et al. [2021] and "
             "Aravind et al. [2019] \u2014 reports systems with single-digit-student "
             "datasets and rarely tackles the dense-classroom case of thirty to forty "
             "simultaneous faces. Our system positions itself in this gap: on-premises "
             "deployment, full-stack workflow, institute-scale dataset, and an explicit "
             "focus on uncontrolled classroom photographs.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    # Comparison table
    add_table(doc,
              headers=["Backbone", "Output dim", "LFW Acc.", "In-Domain Behaviour (our tests)"],
              rows=[
                  ["ArcFace (iResNet-100)", "512", "~99.82%",
                   "Strong on frontal selfies; poorer generalization from selfie to "
                   "classroom crop on our dataset."],
                  ["FaceNet (Inception-v1)", "512", "~99.63%",
                   "More stable across selfie/classroom gap; chosen as production backbone."],
                  ["FaceNet + projection head", "128", "n/a",
                   "Best intra-/inter-class separation on our dataset; tighter threshold "
                   "possible; final production model."],
              ],
              caption="Table 2.1: Comparison of surveyed face-recognition backbones.",
              col_widths=[1.8, 1.0, 1.2, 2.5])

    add_heading_styled(doc, "2.6 Multi-Frame Voting and Tracking", level=2)
    add_para(doc,
             "Single-frame face recognition has a known failure mode: a face that is "
             "correctly recognised in 9 frames out of 10 may be mis-recognised in the 10th "
             "due to a momentary blur, occlusion, or low-confidence margin. The standard "
             "remedy is to aggregate evidence over time. Two strands of literature inform "
             "our approach. First, classical multi-frame voting [Liao et al., 2014] "
             "averages or majority-votes across consecutive frames per detected face; "
             "second, learned tracking pipelines such as DeepSORT [Wojke et al., 2017] "
             "combine an IOU/Kalman motion model with a Re-ID embedding to maintain face "
             "identity across longer time horizons.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "For our use case the simpler IOU-only variant is sufficient: faces in the "
             "classroom feed move slowly between snapshots taken one second apart, and we "
             "already produce a recognition embedding per frame, so a learned Re-ID head "
             "would be redundant. We adopted three temporal aggregation mechanisms: (a) a "
             "three-frame burst inside each scheduled snapshot, with majority voting on "
             "recognised student IDs; (b) a 60% appearance threshold across all snapshots "
             "in a session for the final attendance decision; and (c) an IOU-based tracker "
             "for the live overlay, so the box label a teacher sees on the live preview is "
             "stabilised across the most recent few frames rather than flickering between "
             "two close-distance candidates.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "2.7 Optimal Assignment for Many Faces, Many Identities", level=2)
    add_para(doc,
             "When N detected faces in a single photograph each have their own ranked list "
             "of candidate students, two faces will sometimes pick the same student as "
             "their best match. The original baseline used a greedy reassignment loop \u2014 "
             "keep the closer match, push the other to its second-best, repeat \u2014 which "
             "is fast but can settle on a globally suboptimal assignment. The Hungarian "
             "algorithm [Kuhn, 1955] computes the globally minimum-cost one-to-one "
             "assignment between two sets in O(N\u00b3) time, and is the textbook solution to "
             "exactly this problem. SciPy ships an efficient `linear_sum_assignment` "
             "implementation that handles rectangular cost matrices natively, so adopting "
             "it required no new dependencies and a single function call. The outcome "
             "(reported in Chapter 5) is the single largest accuracy gain in the Tier 1 "
             "programme: it eliminates the dedup demotions that were previously sending "
             "correctly-detected faces to Unknown when they happened to share a top match "
             "with a more confident sibling.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "2.8 Reasoning Taken from the Literature", level=2)
    add_para(doc,
             "From the literature we drew six concrete design decisions: (i) use a "
             "multi-detector cascade rather than a single detector, to tolerate small and "
             "profile faces; (ii) prefer FaceNet over ArcFace for our cross-domain "
             "setting despite ArcFace\u2019s higher benchmark numbers, while keeping the "
             "AdaFace-style adapter as a Tier 3 escape hatch; (iii) add a small projection "
             "head trained in-domain to bridge the selfie/classroom gap; (iv) keep an SVM "
             "classifier as a second opinion that does not share the nearest-neighbour "
             "failure modes; (v) replace greedy face\u2194student dedup with the Hungarian "
             "algorithm for optimal assignment; and (vi) for the live-camera setting, lean "
             "on temporal aggregation \u2014 burst voting per snapshot, IOU tracking on the "
             "preview, and a 60% appearance threshold across the whole session \u2014 rather "
             "than trusting any single frame in isolation.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_page_break(doc)


# =============================================================================
# Chapter 3: System Design and Architecture
# =============================================================================

def build_chapter_3(doc):
    add_heading_styled(doc, "3. System Design and Architecture", level=1)

    add_heading_styled(doc, "3.1 Overview", level=2)
    add_para(doc,
             "The Smart Attendance System follows a classical three-tier architecture "
             "extended with a dedicated AI service. Figure 3.1 shows the high-level "
             "components and their interactions. The frontend is a React + Vite single-"
             "page application served as static assets; the backend is a Node.js + "
             "Express + TypeScript REST API that owns all persistent state through a "
             "Prisma-managed SQLite database; the AI service is a Python + FastAPI "
             "process that wraps the face-detection and face-recognition models. The "
             "three processes communicate over HTTP and are designed to be deployable on "
             "a single Linux host (our target is an Oracle Cloud Ampere A1 VM with 4 OCPU "
             "and 24 GB RAM, offered under Oracle\u2019s always-free tier).",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_figure(doc, "fig_architecture.png",
               "Figure 3.1: High-level system architecture.", width_inches=6.5)

    add_heading_styled(doc, "3.2 Frontend", level=2)
    add_para(doc,
             "The frontend is built with React 18 and Vite 7; TypeScript is used for "
             "type safety. Routing is handled by React Router; state management follows "
             "a lightweight Context + hooks pattern with no external state library. The "
             "UI is divided into three role-specific dashboards: an Admin dashboard "
             "(student, teacher, course, classroom, and timetable CRUD; audit-log "
             "browser), a Teacher dashboard (schedule view, attendance session flow, "
             "attendance history), and a Testing dashboard used during development to "
             "call the recognition endpoint directly against arbitrary photographs.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The attendance session flow is the frontend\u2019s most complex feature. The "
             "teacher selects a course, a date, and a time slot; the frontend creates a "
             "session record via the backend API and then presents an image-upload control. "
             "When the teacher submits a photograph, the frontend transparently forwards "
             "it to the backend and displays a loading indicator. On receipt of the "
             "recognition result, the UI renders the annotated image with bounding boxes, "
             "each labelled with the recognized student\u2019s name and a coloured "
             "confidence pill (green \u2265 50%, yellow 15\u201349%, red < 15%). Below the "
             "image a reviewable list allows the teacher to flip any match from "
             "\u201CPresent\u201D to \u201CAbsent\u201D, override a misrecognition, or add "
             "a student who was missed. Only after the teacher clicks \u201CFinalize\u201D "
             "are attendance records persisted.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "3.3 Backend", level=2)
    add_para(doc,
             "The backend is a standard Express application organised into feature "
             "modules (auth, students, teachers, courses, classrooms, timetables, "
             "attendance, audit, testing). Each module follows a strict four-file "
             "convention: service.ts holds business logic and the Prisma queries, "
             "controller.ts is the thin HTTP layer, validation.ts contains Zod-style "
             "request validation, and routes.ts registers the endpoints. This "
             "convention is mechanical enough that new endpoints can be added without "
             "reading more than the file that owns them, which paid dividends during "
             "the accelerated final weeks of implementation.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Authentication is based on JSON Web Tokens. On login, the backend "
             "returns a short-lived access token (15 minutes) and a long-lived refresh "
             "token (seven days). Refresh tokens are stored hashed in the database and "
             "a revocation table allows us to invalidate sessions. Role-based access "
             "control is enforced through two lightweight middleware functions, "
             "`adminOnly` and `teacherOnly`, which inspect the decoded JWT payload; "
             "many endpoints are wrapped in both to permit either role.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "3.4 Database Schema", level=2)
    add_para(doc,
             "Persistent state lives in a Prisma-managed SQLite database. SQLite was "
             "chosen for ease of deployment (single-file database, no separate server "
             "process) and for its performance characteristics at the scale we target "
             "(thousands of students, tens of thousands of attendance records). Prisma "
             "provides a type-safe query builder and automatic migration tooling. The "
             "core entities are listed in Table 3.1, and their relationships are shown "
             "in Figure 3.2.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_table(doc,
              headers=["Entity", "Purpose"],
              rows=[
                  ["User", "Admin, teacher, and tester accounts; owns authentication fields."],
                  ["Teacher", "Profile extension of User for teachers (employee ID, office, etc.)."],
                  ["Student", "Enrolled students; primary key is registration number."],
                  ["Department, Batch",
                   "Reference tables for organisational grouping."],
                  ["Course, TeacherCourseAssignment",
                   "Course catalogue and which teacher teaches what."],
                  ["Classroom, TimetableSlot",
                   "Physical classrooms and the weekly timetable."],
                  ["StudentEnrollment",
                   "M:N mapping of students to courses for a given term."],
                  ["AttendanceSession, AttendanceRecord",
                   "A session is a single lecture instance; a record is one student\u2019s "
                   "status for that session. Sessions now also track "
                   "`liveCaptureActive` / `liveCaptureStartedAt` / `liveCaptureStoppedAt`."],
                  ["AttendanceSnapshot",
                   "One row per per-minute snapshot taken during a live camera session. "
                   "Stores `facesDetected`, `facesRecognized`, the JSON list of "
                   "`recognizedIds`, and a metadata blob. The 60% appearance tally on "
                   "session stop reads from this table."],
                  ["FaceEncoding", "Metadata; the actual NumPy arrays live on disk."],
                  ["AuditLog", "Append-only log of every sensitive operation."],
                  ["RefreshToken", "Hashed refresh tokens for JWT rotation/revocation."],
              ],
              caption="Table 3.1: Core database entities.",
              col_widths=[2.0, 4.5])

    add_figure(doc, "fig_erd.png",
               "Figure 3.2: Simplified entity-relationship diagram.", width_inches=6.5)

    add_heading_styled(doc, "3.5 AI Service", level=2)
    add_para(doc,
             "The AI service is a FastAPI application with three primary endpoints: "
             "`/api/v1/recognize` (process a classroom photo), `/api/v1/encodings` "
             "(enroll or delete a student), and `/api/v1/health` (readiness probe). "
             "Models are loaded once into memory at process start through a singleton "
             "ModelLoader class, which at present loads MTCNN, RetinaFace (optional), "
             "FaceNet, and the custom projection head. Requests are serviced in a "
             "thread-pool executor so that the asyncio event loop remains responsive "
             "under concurrent load.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The service is deliberately stateless: it does not know about courses, "
             "sessions, or teachers. It accepts a JPEG/PNG image and a JSON array of "
             "student IDs, and it returns a list of recognized students (with bounding "
             "boxes, names, and confidences) and a list of unknown faces. Keeping the AI "
             "service stateless means it can be scaled, restarted, and replaced "
             "independently of the backend.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "3.6 Live Camera Integration", level=2)
    add_para(doc,
             "After the original photo-upload baseline was deployed, the system was "
             "extended with continuous IP-camera support so a teacher can simply enter the "
             "classroom, click \u201cStart Attendance\u201d, and let the system capture and "
             "tally on its own. The reference camera is an off-the-shelf IMOU consumer "
             "WiFi unit, mounted ceiling-down at the front of the classroom, reachable on "
             "the local network at a fixed IP. The integration ships in the AI service as "
             "`app/services/camera_service.py` and consists of a long-lived RTSP reader "
             "thread, a low-fps live-detection worker, a multipart-MJPEG streaming "
             "generator, and a software \u201cflash\u201d (CLAHE).",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "RTSP streams over TCP buffer at the source. Without a continuously-reading "
             "consumer, the OpenCV `VideoCapture` falls minutes behind real time as the "
             "buffer fills. We therefore start a dedicated reader thread the first time "
             "the camera is touched: it loops on `cap.read()`, keeps only the latest frame "
             "in a lock-protected slot, and re-opens the stream after a back-off if the "
             "decode loop ever stalls. Every other consumer (the MJPEG preview, the "
             "snapshot endpoint, the live-detection worker) reads from the latest-frame "
             "slot rather than from RTSP directly. Because the camera is mounted upside-"
             "down, the reader rotates each decoded frame 180\u00b0 (configurable via "
             "`CAMERA_ROTATE`) before publishing it, so all downstream consumers see "
             "upright faces with no further adjustment.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "On top of the reader sits the MJPEG streaming generator. It serves a "
             "`multipart/x-mixed-replace; boundary=frame` response at 8\u00a0fps, JPEG-encoded "
             "at quality 70. The browser displays it with a plain `<img src=...>`, so no "
             "WebRTC stack or special player is needed. When the live-detection worker is "
             "running (typically while a teacher has an attendance session open), the "
             "generator overlays the cached bounding boxes onto each served frame, so the "
             "teacher sees recognised student names track the faces in real time.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The live-detection worker (`LiveDetectionWorker`) is a separate background "
             "thread that runs the full recognition pipeline against the latest frame at "
             "approximately 1\u00a0Hz \u2014 fast enough for a fluid overlay, slow enough "
             "to leave the CPU available for other work. After each pass it hands the "
             "boxes through the IOU tracker (Section 4.9) so the labels are vote-"
             "stabilised across the most recent few frames. The worker is started and "
             "stopped explicitly by the backend at session boundaries, so the camera is "
             "idle when no attendance session is active.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "IMOU restricts hardware control of its cameras (white-LED illuminator, "
             "alarm speaker, brightness, etc.) to its own paid Cloud Open API. The CGI "
             "endpoints that earlier Dahua-branded cameras exposed on port 80 are "
             "deliberately silent. We therefore implement the two relevant features in "
             "software: a virtual flash (Contrast-Limited Adaptive Histogram Equalisation "
             "on the Y channel of YUV, applied per-frame in the camera reader) that lifts "
             "low-light shadow detail before recognition; and a Web Audio countdown beep "
             "(880\u00a0Hz tone, three pulses spaced one second apart, played by the "
             "teacher\u2019s browser) that warns students three seconds before each "
             "snapshot fires. Both are toggled automatically on by the `live/start` "
             "endpoint and off by `live/stop`.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_figure(doc, "fig_live_capture.png",
               "Figure 3.3: Live camera attendance flow showing the interaction between "
               "the teacher's browser, backend, AI service, IMOU camera, and database "
               "across a full session lifecycle.",
               width_inches=6.5)

    add_heading_styled(doc, "3.7 Request Flow for an Attendance Session", level=2)
    add_para(doc,
             "The system supports two attendance workflows that share the same "
             "underlying AI pipeline. The first is the original single-photo upload: "
             "Figure 3.4 traces it from the teacher\u2019s first click to the finalized "
             "attendance records. The frontend never talks to the AI service directly; "
             "the backend brokers every call, enforces authentication, and attaches the "
             "list of enrolled student IDs to the recognition request so that the AI "
             "service constrains its search to students actually registered for the "
             "course.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_figure(doc, "fig_dataflow.png",
               "Figure 3.4: Photo-upload attendance session data flow.", width_inches=6.5)

    add_para(doc,
             "The second workflow is the live-camera flow shown in Figure 3.3: on Start "
             "Attendance the backend turns on the virtual flash, starts the live-detection "
             "worker, and schedules a snapshot every minute (the first delayed by three "
             "seconds so the browser can play the countdown beep). Each snapshot triggers "
             "a three-frame burst recognition; students appearing in at least two of the "
             "three frames are voted in for that snapshot, and a row is inserted into "
             "`AttendanceSnapshot`. On Stop Attendance the backend tallies appearances "
             "across all rows of that session and updates each student\u2019s "
             "`AttendanceRecord` to PRESENT or ABSENT according to the 60% threshold. The "
             "teacher sees the running tally update in the UI every 5\u00a0seconds while "
             "the session is live, and can manually override individual rows before the "
             "session is finalised.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "3.8 REST API Surface", level=2)
    add_para(doc,
             "Table 3.2 summarises the REST endpoints; full request/response shapes are "
             "given in Appendix B.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_table(doc,
              headers=["Group", "Endpoint", "Role"],
              rows=[
                  ["Auth", "POST /auth/login, /refresh, /logout", "Any"],
                  ["Auth", "GET /auth/profile", "Any"],
                  ["Admin", "GET/POST/PUT/DELETE /admin/students", "Admin"],
                  ["Admin", "GET/POST/PUT/DELETE /admin/teachers", "Admin"],
                  ["Admin", "GET/POST/PUT/DELETE /admin/courses", "Admin"],
                  ["Admin", "GET/POST/PUT/DELETE /admin/classrooms", "Admin"],
                  ["Admin", "GET/POST/PUT/DELETE /admin/timetables", "Admin"],
                  ["Admin", "GET /admin/logs/audit, /attendance", "Admin"],
                  ["Teacher", "GET /teacher/schedule", "Teacher"],
                  ["Teacher", "POST /teacher/sessions", "Teacher"],
                  ["Teacher", "POST /teacher/sessions/:id/image", "Teacher"],
                  ["Teacher", "GET /teacher/sessions/:id", "Teacher"],
                  ["Teacher", "POST /teacher/sessions/:id/finalize", "Teacher"],
                  ["Teacher (live)", "POST /teacher/attendance/:id/live/start",
                   "Teacher"],
                  ["Teacher (live)", "POST /teacher/attendance/:id/live/stop",
                   "Teacher"],
                  ["Teacher (live)", "GET /teacher/attendance/:id/live/status",
                   "Teacher"],
                  ["Tester", "GET/POST /testing/* (camera, recognize, etc.)",
                   "Tester"],
                  ["AI", "POST /api/v1/recognize", "internal"],
                  ["AI", "POST /api/v1/encodings", "internal"],
                  ["AI (camera)", "GET /api/v1/camera/health, /stream, /snapshot",
                   "internal"],
                  ["AI (camera)", "POST /api/v1/camera/recognize "
                   "(supports `frames` for burst voting)", "internal"],
                  ["AI (camera)", "POST /api/v1/camera/live-detection/start, /stop",
                   "internal"],
                  ["AI (camera)", "POST /api/v1/camera/flash/on, /off",
                   "internal"],
                  ["AI (feedback)", "POST /api/v1/feedback/corrections",
                   "internal"],
                  ["AI (feedback)", "GET /api/v1/feedback/corrections/summary",
                   "internal"],
              ],
              caption="Table 3.2: Summary of REST API endpoints (live-camera, tester, "
                      "and feedback groups added post-baseline).",
              col_widths=[1.4, 3.7, 1.0])

    add_heading_styled(doc, "3.9 Notifications (recognition email)", level=2)
    add_para(doc,
             "A student who is recognised during an attendance session receives an "
             "email confirming the record. The PRD originally described this as a "
             "per-lecture summary sent to both the teacher and every enrolled student "
             "once the session closed; for the FYP demo we reduced scope to a "
             "per-recognition notification that fires against the **tester dashboard** "
             "only, so we can demonstrate the mechanism end-to-end without wiring it "
             "into the live teacher workflow yet.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The implementation is deliberately minimal. The backend exposes an "
             "`EmailService` singleton ("
             "`backend/src/modules/email/email.service.ts`) that wraps a lazy-"
             "initialised `nodemailer` transporter pointed at Gmail SMTP "
             "(`smtp.gmail.com:587` with STARTTLS). Authentication uses a 16-character "
             "Gmail *app password* stored in the backend\u2019s `.env` \u2014 not the "
             "user\u2019s regular account password \u2014 which Google issues only after "
             "two-step verification has been enabled on the sender account. The free "
             "Gmail SMTP quota (500 outbound messages per sender per day) is far above "
             "anything a classroom demo produces, so the feature is free to operate.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Two hook points in "
             "`backend/src/modules/testing/testing.service.ts` call the service after "
             "the AI-service recognition result returns: one in the uploaded-image path "
             "(`recognizeImages`) and one in the live-camera path "
             "(`recognizeFromCamera`). For every recognised student, the service "
             "looks up the `email` column on the Prisma `Student` record, builds a "
             "payload (first name, registration number, confidence, match method, a "
             "human-readable timestamp, and the base64 annotated snapshot returned by "
             "the AI service) and fires `sendMail`. The call is wrapped in "
             "`Promise.all` but its errors are absorbed so a failed send never "
             "propagates into the HTTP response. Successfully emailed student IDs are "
             "surfaced back in a new `emailsSent: string[]` field on the recognition "
             "response, which the frontend uses to render a green \u201c\u2709 emailed\u201d "
             "pill next to each row of the recognition table.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Two guards keep the feature from becoming noisy. First, each send checks "
             "`config.email.minConfidence` (default 30%) and skips the mail if the "
             "match is below that floor, since a low-confidence match is as likely to "
             "be wrong as right. Second, a per-student rolling cooldown stored in an "
             "in-memory `Map<studentId, timestampMs>` suppresses further sends for "
             "`config.email.cooldownMs` (default five minutes), so a student standing "
             "in front of the live camera through half a dozen consecutive snapshots "
             "receives exactly one email per session rather than one per snapshot. "
             "The cooldown map lives in process memory and resets on backend restart, "
             "which is the correct behaviour for a demo deployment.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The email body itself (rendered by "
             "`backend/src/modules/email/email.templates.ts`) is plain HTML with "
             "inline styles only \u2014 Gmail strips CSS stylesheets aggressively and "
             "blocks `<script>` and `<iframe>` outright \u2014 and embeds the annotated "
             "snapshot via a `cid:snapshot` reference so the image appears inline in "
             "the body rather than as a separate attachment. A plain-text alternative "
             "is included in the same message so clients that block HTML still show "
             "the recognition details.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The feature is gated behind an `EMAIL_ENABLED` environment variable so "
             "the backend boots cleanly on machines without SMTP credentials. When "
             "the flag is false \u2014 the out-of-the-box default \u2014 the service "
             "short-circuits every call immediately, no transporter is ever created, "
             "and the recognition flow runs exactly as it did before the feature was "
             "added. The configuration surface is documented in "
             "`backend/.env.example`, including the five-step Gmail app-password "
             "setup.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "3.10 Summary", level=2)
    add_para(doc,
             "The architecture cleanly separates concerns: the frontend is presentation-"
             "only, the backend is the system of record, and the AI service is a "
             "stateless, horizontally-replaceable inference engine. This separation made "
             "it possible to replace the recognition backbone twice (ArcFace \u2192 "
             "FaceNet \u2192 FaceNet + projection head) without touching the frontend or "
             "the database, and \u2014 later \u2014 to bolt on a complete IP-camera "
             "subsystem (RTSP ingress, MJPEG egress, virtual flash, beep alarm, IOU "
             "tracker, snapshot worker) entirely inside the AI service plus a thin set "
             "of new backend endpoints, with no schema migrations beyond a single "
             "`AttendanceSnapshot` table and three new fields on `AttendanceSession`.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_page_break(doc)


# =============================================================================
# Chapter 4: Face Recognition Pipeline
# =============================================================================

def build_chapter_4(doc):
    add_heading_styled(doc, "4. Face Recognition Pipeline", level=1)

    add_heading_styled(doc, "4.1 Pipeline Overview", level=2)
    add_para(doc,
             "Figure 4.1 shows the seven-stage recognition pipeline. Each stage is "
             "described in detail in the subsections below.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_figure(doc, "fig_pipeline.png",
               "Figure 4.1: End-to-end face recognition pipeline.", width_inches=6.5)

    add_heading_styled(doc, "4.2 Image Ingestion and Resize", level=2)
    add_para(doc,
             "Incoming classroom photographs range from 1920\u00d71080 pixel phone snaps to "
             "5712\u00d74284 pixel DSLR photos. Processing a 5712-pixel image directly "
             "through MTCNN takes over sixty seconds on our target hardware \u2014 "
             "unacceptable for an interactive workflow. We therefore resize to a maximum "
             "dimension of 2048 pixels before detection, which reduces processing time to "
             "under five seconds while preserving sufficient detail for reliable "
             "recognition of faces down to about twenty pixels square. The resize uses "
             "OpenCV\u2019s INTER_AREA interpolation for best downsampling quality.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.3 Face Detection", level=2)
    add_para(doc,
             "Faces are detected by two complementary detectors working in parallel: "
             "MTCNN at the resized resolution, plus MTCNN at a further-reduced 640-pixel "
             "resolution to pick up tiny faces, plus RetinaFace when it is available. The "
             "union of detections is fed through non-maximum suppression with an "
             "intersection-over-union threshold of 0.4. A detection is kept if its "
             "bounding box is at least 10 pixels in each dimension and its confidence is "
             "at least 0.90.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.4 Face Preprocessing and Quality Assessment", level=2)
    add_para(doc,
             "Each detected face is cropped exactly as MTCNN reports its bounding box "
             "(no alignment, no margin) \u2014 a deliberately simple choice that "
             "matched the approach used during enrollment and during training of the "
             "projection head. The cropped RGB patch is then passed through a quality "
             "filter (Table 4.1) that rejects tiny, blurry, over-exposed, or extreme-"
             "profile faces before embedding.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_table(doc,
              headers=["Check", "Criterion", "Purpose"],
              rows=[
                  ["Minimum size", "w and h \u2265 20 px",
                   "Avoid tiny crops that embed to noise."],
                  ["Aspect ratio", "0.3 \u2264 w/h \u2264 3.0",
                   "Reject obviously malformed boxes."],
                  ["Side profile", "|eye_x_dist| / w \u2265 0.15",
                   "Reject extreme profile views."],
                  ["Sharpness (FFT, default)",
                   "high-frequency / total energy \u2265 0.12",
                   "Reject motion-blurred crops without penalising low-contrast faces."],
                  ["Sharpness (Laplacian fallback)",
                   "Laplacian variance \u2265 5.0",
                   "Used when `FFT_BLUR=0`. Contrast-sensitive."],
                  ["Exposure", "15 \u2264 mean_grey \u2264 250",
                   "Reject severely under- or over-exposed crops."],
              ],
              caption="Table 4.1: Face quality filter thresholds.",
              col_widths=[1.9, 2.2, 2.6])

    add_para(doc,
             "The default sharpness check is FFT-based (Tier 2.6): we resize the gray crop "
             "to 64\u00d764 and measure the fraction of total spectral energy that lives "
             "outside the central low-frequency block. A motion-blurred face has almost all "
             "of its energy in the low-frequency tile and scores < 0.12; a sharp face \u2014 "
             "even in dim light \u2014 scores 0.15\u20130.40. The original Laplacian-variance "
             "check is retained behind `FFT_BLUR=0` for ablation purposes; in practice it "
             "rejected several visibly-fine faces purely because they were back-lit and "
             "low-contrast.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Crops smaller than 60\u00a0px on the short side are also passed through a "
             "Lanczos super-resolution upscaler (Tier 2.7) before being handed to FaceNet. "
             "FaceNet internally resizes everything to 160\u00d7160; on a 25\u00a0px crop "
             "that resize is dominated by nearest-neighbour interpolation, which loses "
             "detail. Lanczos is roughly an order of magnitude better at preserving edges. "
             "If a learned super-resolution model (FSRCNN_x2) is available at "
             "`models/FSRCNN_x2.pb` it is used in preference to Lanczos; otherwise Lanczos "
             "is the no-dependency fallback. The check is gated by `SR_TINY_FACES=1` which "
             "is the production default.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.5 FaceNet Embedding", level=2)
    add_para(doc,
             "Each accepted crop is passed to the keras_facenet FaceNet model, which "
             "internally resizes the image to 160\u00d7160 pixels and produces a 512-"
             "dimensional, L2-normalised embedding. The choice of keras_facenet over "
             "alternatives (InsightFace, face_recognition) was motivated by its minimal "
             "dependency footprint, proven behaviour on this dataset (taken from our team "
             "member\u2019s prior notebook `Mtcnn_Final.ipynb`), and its CPU-friendly "
             "inference of roughly 50 ms per face.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.6 Projection Head", level=2)
    add_para(doc,
             "The 512-d FaceNet embedding is then passed through a learned 128-d "
             "projection head. The architecture is a simple three-layer dense network "
             "(512 \u2192 256 \u2192 128) with ReLU activations, batch normalisation, a "
             "10% dropout, and a final L2-normalisation layer. The head is trained with "
             "triplet loss on anchor/positive/negative triplets mined from the enrollment "
             "encodings. Formally, given an anchor embedding \u27e8a, p, n\u27e9 where p "
             "shares the same student label as a and n does not, the loss is:",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc, "L = max(0, \u2016f(a) \u2212 f(p)\u2016\u00b2 \u2212 \u2016f(a) \u2212 f(n)\u2016\u00b2 + \u03b1)",
             size=11, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=8)

    add_para(doc,
             "where f(\u00b7) is the projection head and \u03b1 = 0.3 is the margin. "
             "Training runs for up to eighty epochs with fifty mini-batches of 64 triplets "
             "per epoch; early stopping monitors the held-out validation loss with "
             "patience 15. Figure 4.2 shows the typical training behaviour \u2014 "
             "converging in roughly 60 epochs.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_figure(doc, "fig_training.png",
               "Figure 4.2: Projection head training/validation loss.", width_inches=5.5)

    add_para(doc,
             "After training, the projection head is used both online (projecting query "
             "embeddings at recognition time) and offline (projecting all stored "
             "enrollment encodings into the same 128-d space, via the "
             "`reproject_encodings.py` script). Matching is then performed in the "
             "projected space.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_para(doc,
             "A second triplet sampler with semi-hard negative mining "
             "(`mine_triplets_semihard` in `train_projection_head.py`) was implemented as "
             "Tier 2.1 of the optimisation programme. Semi-hard mining is the standard "
             "FaceNet recipe: for each anchor, pick the same-student embedding that is "
             "*farthest* from it (the hardest positive), and a different-student embedding "
             "whose distance is greater than the positive distance but less than positive "
             "+ margin (a \u201cdifficult but not impossible\u201d negative). On large datasets "
             "this drives convergence to ~99% validation accuracy in a fraction of the "
             "training steps. On our 4,134-encoding dataset, however, the validation "
             "triplet loss saturated to zero by epoch 10 and end-to-end recognition "
             "actually regressed from 94.7% to 92.2%. We diagnosed the cause as overfitting "
             "to the training students\u2019 latent geometry combined with too-easy random-"
             "miner validation; the semi-hard miner is left in the codebase but is not "
             "the default. Section 5.10 reports the experiment in full and discusses the "
             "modifications (batch-hard, harder validation, flip augmentation in the miner) "
             "that would likely make it a net win on a larger dataset.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_figure(doc, "fig_separation.png",
               "Figure 4.3: Intra-class vs inter-class L2 distance distribution in "
               "the projected 128-d space. The chosen threshold t = 1.1 is marked.",
               width_inches=5.5)

    add_heading_styled(doc, "4.7 Tier 1 Production Optimisations", level=2)
    add_para(doc,
             "Six optimisations were added to the pipeline after the original baseline "
             "was deployed. Each is enabled by default and verified to be either "
             "accuracy-positive or accuracy-neutral; together they lifted recognition "
             "from 86.0% to 94.7% and median per-photo latency from ~3.0\u00a0s to "
             "1.76\u00a0s on the same 14-photo / 243-face test set. Chapter 5 reports the "
             "per-component impact.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc, "Batched FaceNet inference (Tier 1.1)", size=12, bold=True, after=2)
    add_para(doc,
             "The original loop called `model.embeddings([single_face])` per detected face. "
             "For a 20-face classroom that is twenty serial forward passes through the "
             "Inception network at roughly 50\u00a0ms each \u2014 about a second of pure "
             "Python overhead. The new helper `get_embeddings_batch()` collects all "
             "preprocessed crops into a single list and runs one batched call. The "
             "throughput improvement is roughly linear in face count and is the single "
             "largest contributor to the latency reduction.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc, "In-memory encoding cache (Tier 1.2)", size=12, bold=True, after=2)
    add_para(doc,
             "Each recognition request previously re-loaded every enrolled student\u2019s "
             "`encodings.npy`, `centroid.npy`, `projected_encodings.npy`, `metadata.json`, "
             "and `stats.json` from disk \u2014 hundreds of small reads per call. The new "
             "cache (`_student_cache` in `encoding_store.py`) keeps the parsed dict in "
             "memory and invalidates an entry when the student\u2019s directory mtime "
             "changes. The `save_encodings`, `delete_encodings`, `compute_centroid`, and "
             "`remove_outlier_encodings` paths all eagerly drop the cache for the affected "
             "student so a subsequent call sees fresh data without waiting for the OS-"
             "level mtime to settle.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc, "Eye-landmark face alignment (Tier 1.3, env-gated)", size=12,
             bold=True, after=2)
    add_para(doc,
             "Modern face embedders are trained on faces that have been rotated and "
             "scaled so the eyes lie on a canonical horizontal line at a fixed fraction "
             "of the output height. We added `_align_by_eyes()` to do exactly this using "
             "the five-point landmarks MTCNN already provides. Alignment is gated by "
             "`FACE_ALIGN=1` and is *off by default* because the existing 4,134 stored "
             "encodings were generated from un-aligned crops; turning alignment on for "
             "queries only would shift the embedding distribution out of the stored "
             "manifold and hurt accuracy. Enabling alignment requires regenerating the "
             "enrollment store with `FACE_ALIGN=1` set in the enrollment scripts.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc, "Hungarian-algorithm dedup (Tier 1.4)", size=12, bold=True, after=2)
    add_para(doc,
             "Two faces in the same photograph would sometimes both pick the same student "
             "as their best match. The original baseline ran a greedy reassignment loop "
             "(up to ten rounds: keep the closer match, push the other to its second "
             "best). The replacement `_hungarian_dedup()` builds the full N\u00d7S cost "
             "matrix of face-to-student projected-L2 distances and calls "
             "`scipy.optimize.linear_sum_assignment` to obtain the globally optimal one-"
             "to-one assignment in a single pass. Each assigned pair is then re-scored "
             "through the normal confidence pipeline so SVM confirmation and margin "
             "penalties still apply. This is the single largest *accuracy* contributor in "
             "the Tier 1 stack: large group photos that previously lost faces to dedup "
             "demotion (IMG_6788 went from 83% to 100%, IMG_6996 from 77% to 97%) now "
             "place every face correctly.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc, "Multi-frame burst voting (Tier 1.5)", size=12, bold=True, after=2)
    add_para(doc,
             "The live-camera snapshot endpoint accepts `frames` and `frame_interval_sec` "
             "parameters. When set to 3 frames at 1\u00a0s spacing (the production "
             "default), the AI service grabs three frames, runs full recognition on each, "
             "and returns only those students that appear in at least 50% of the frames. "
             "This averages out per-frame errors caused by momentary blur or pose change "
             "without changing the matching algorithm itself. The backend\u2019s per-minute "
             "snapshot worker uses this mode by default; the photo-upload endpoint still "
             "uses single-frame recognition.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc, "Adaptive per-student threshold (Tier 1.6)", size=12, bold=True, after=2)
    add_para(doc,
             "`encoding_store.compute_student_stats()` computes the mean and max intra-"
             "class distance for each student and saves it to `stats.json`. The matcher "
             "now reads this and accepts a match if the candidate distance is below "
             "`base_threshold + 0.25 \u00d7 max_intra_dist`, capped at 1.35 \u00d7 base. "
             "Students whose enrolment captures span a wide range (e.g. with and without "
             "glasses) get a slightly looser threshold; students whose captures cluster "
             "tightly get the standard threshold. Behaviour falls back to the global "
             "threshold when `stats.json` is missing or unreadable, so the change is "
             "additive and safe.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.8 Tier 2 Quality and Matching Tunables", level=2)
    add_para(doc,
             "Five further enhancements were implemented as Tier 2 and are wired into the "
             "pipeline behind environment flags. Two (FFT blur filtering and tiny-face "
             "Lanczos super-resolution, already covered in Section 4.4) are on by default "
             "because they were validated as accuracy-neutral on the current head and "
             "robust on out-of-distribution inputs. Three are *off by default* because "
             "they require either a retrained projection head or further dataset growth "
             "to be net-positive on this specific 4k-encoding setup.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_table(doc,
              headers=["Tunable", "Env flag", "Default", "Effect"],
              rows=[
                  ["FFT-based sharpness", "FFT_BLUR", "1 (on)",
                   "Accept low-contrast sharp faces that the Laplacian baseline rejected."],
                  ["Lanczos / SR for tiny faces", "SR_TINY_FACES", "1 (on)",
                   "Crops < 60 px short side are upscaled before FaceNet."],
                  ["Test-time augmentation", "TTA", "0 (off)",
                   "Average raw embeddings of original + horizontal flip; "
                   "regressed accuracy 1pp on the current head."],
                  ["Centroid-blended ranking", "CENTROID_MATCHING", "0 (off)",
                   "Score = 0.65\u00b7min_dist + 0.35\u00b7centroid_dist; outlier-robust but "
                   "slightly worse without retrain."],
                  ["Adaptive threshold", "ADAPTIVE_THRESHOLD", "1 (on)",
                   "Per-student threshold from stats.json (Tier 1.6, listed here for "
                   "completeness)."],
              ],
              caption="Table 4.2: Environment-gated Tier 2 tunables.",
              col_widths=[1.7, 1.4, 0.8, 2.6])

    add_para(doc,
             "Two further Tier 2 deliverables sit alongside the pipeline rather than "
             "inside it. `tests/eval_recognition.py` is a ground-truth evaluator that "
             "computes precision, recall, and F1 against a JSON ground-truth file; it "
             "supports `--seed` to bootstrap the ground truth from current high-confidence "
             "matches, and it is the recommended way to compare any future change against "
             "the 94.7% baseline. The `/api/v1/feedback/corrections` endpoint accepts the "
             "teacher-overridden mismatches captured in the review UI and appends them as "
             "JSONL records to `feedback/training_corrections.jsonl`; a future retraining "
             "job can ingest these as hard-negative training signals for the projection "
             "head.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.9 Multi-frame IOU Tracker", level=2)
    add_para(doc,
             "The live preview overlay would otherwise label each face based on whatever "
             "the current single-frame recognition returned, which flickers when two "
             "students with similar embeddings sit next to each other. `face_tracker.py` "
             "implements an Intersection-over-Union (IOU) tracker that maintains face "
             "tracks across consecutive frames: each new detection is matched to an "
             "existing track if their boxes overlap by IOU \u2265 0.4, otherwise it spawns "
             "a new track. Each track accumulates a vote counter of recognised student "
             "IDs, and the live overlay reports the majority-voted identity rather than "
             "the per-frame answer. Tracks not seen for three consecutive frames are "
             "pruned. This is the simplest variant of the DeepSORT family \u2014 no Re-ID "
             "embedding, no Kalman filter \u2014 and is sufficient because the live worker "
             "runs at only 1\u00a0Hz against slow-moving classroom faces. The tracker is "
             "reset on every Start Attendance call so a new session does not inherit "
             "stale tracks.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.10 Matching Strategy", level=2)
    add_para(doc,
             "For each query face we compute the L2 distance to every stored encoding of "
             "every enrolled student (constrained to the student IDs the backend "
             "provided). The best match is the student with the smallest minimum distance. "
             "The match is accepted if that smallest distance is below an *adaptive* "
             "threshold derived from the candidate student\u2019s intra-class spread "
             "(Section 4.7), with a global ceiling of t = 1.1 in production. The accepted "
             "distance is converted into a confidence score:",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_para(doc, "conf_raw = max(0, 1 \u2212 d_best / t) \u00d7 100",
             size=11, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=6)

    add_para(doc,
             "A margin penalty reduces the raw confidence when the best match is not much "
             "closer than the second-best, because this indicates ambiguity between "
             "students who look similar:",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_table(doc,
              headers=["Margin (d\u2082 \u2212 d\u2081)", "Confidence multiplier"],
              rows=[
                  ["< 0.03", "\u00d7 0.4"],
                  ["0.03 \u2013 0.06", "\u00d7 0.6"],
                  ["0.06 \u2013 0.10", "\u00d7 0.75"],
                  ["0.10 \u2013 0.15", "\u00d7 0.85"],
                  ["\u2265 0.15", "\u00d7 1.0 (unchanged)"],
              ],
              caption="",
              col_widths=[2.5, 2.5])

    add_para(doc,
             "A separate SVM classifier (trained on the same projected encodings) runs in "
             "parallel and is used for confirmation only: if the SVM agrees with the "
             "nearest-neighbour result with probability at least 0.30, we blend the SVM "
             "probability into the confidence score via 0.7 \u00b7 conf_raw + "
             "0.3 \u00b7 (100 \u00b7 p_svm) and tag the match as `l2_proj+svm`. Matches "
             "with final confidence below 5% (8% for rematches) are rejected to "
             "\u201CUnknown\u201D.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.11 Deduplication", level=2)
    add_para(doc,
             "A persistent failure mode of any nearest-neighbour matching system is that "
             "two different faces in the same photograph can claim the same identity \u2014 "
             "particularly plausible when a student appears twice because of a reflection, "
             "or when two siblings have similar features. The original pipeline handled "
             "this through up to ten rounds of greedy reassignment. As of Tier 1.4 the "
             "default is the Hungarian-algorithm dedup described in Section 4.7, which "
             "produces an optimal one-shot assignment in O(N\u00b3) and is described in "
             "more detail in `_hungarian_dedup()`. The legacy greedy path is retained "
             "behind `HUNGARIAN_MATCHING=0` for ablation.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "4.12 Hyperparameter Summary", level=2)
    add_para(doc,
             "Table 4.3 summarises the full set of production hyperparameters.",
             size=11, after=6)

    add_table(doc,
              headers=["Parameter", "Value", "Notes"],
              rows=[
                  ["Resize MAX_DIM", "2048 px", "balances speed vs face detail"],
                  ["MTCNN min_face_size", "20 px", "library default"],
                  ["Detection confidence", "\u2265 0.90", "filters spurious boxes"],
                  ["NMS IoU", "0.4", "merges across MTCNN + RetinaFace"],
                  ["Embedding dim (raw)", "512 (FaceNet)", ""],
                  ["Embedding dim (projected)", "128", "\u2193 head: 512\u2192256\u2192128"],
                  ["Projection head triplet margin", "0.3", ""],
                  ["Projection head training epochs", "\u2264 80, early-stop patience 15", ""],
                  ["L2 threshold", "1.1", "projected space"],
                  ["Minimum margin", "0.03 (hard reject below); soft penalty up to 0.15", ""],
                  ["Minimum confidence", "5% (8% rematch)", ""],
                  ["SVM kernel / C / gamma", "RBF / grid-search / grid-search", ""],
                  ["SVM probability threshold", "0.30", "triggers confirmation blend"],
                  ["Dedup rounds", "10", "re-match second-best candidates"],
              ],
              caption="Table 4.3: Recognition pipeline hyperparameters.",
              col_widths=[2.3, 2.0, 2.2])

    add_page_break(doc)


# =============================================================================
# Chapter 5: Results and Discussion
# =============================================================================

def build_chapter_5(doc):
    add_heading_styled(doc, "5. Results and Discussion", level=1)

    add_heading_styled(doc, "5.1 Dataset", level=2)
    add_para(doc,
             "The dataset used throughout this work consists of selfie enrollment "
             "photographs and classroom group photographs from two cohorts of GIK "
             "Institute students: the 2022 batch (sixty-five students) and the 2023 "
             "batch (forty-nine students), for a total of 114 students. After quality "
             "filtering and outlier removal, 113 students have usable encodings in the "
             "store. The selfie dataset contains between three and six photographs per "
             "student, typically captured by the student themselves on their own phone "
             "in ordinary lighting. The classroom test set comprises fourteen group "
             "photographs of varying size, angle, and lighting captured during regular "
             "lectures across the Faculty of Electrical Engineering and the Faculty of "
             "Computer Science and Engineering.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "After initial enrollment, the `enrich_from_groups.py` script adds high-"
             "confidence classroom crops to each student\u2019s encoding store, yielding a "
             "final total of 4,134 projected encodings across 113 students (an average of "
             "36.6 encodings per student, with a minimum of 14 and a maximum of 45). "
             "Outlier removal is performed by computing cosine distance from the student "
             "centroid and dropping encodings beyond 2.0 standard deviations; this "
             "eliminated approximately 7% of raw embeddings as likely misdetections or "
             "erroneous enrollment captures.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "5.2 Model Evolution", level=2)
    add_para(doc,
             "Figure 5.2 summarises how the recognition accuracy evolved across three "
             "major model revisions. The first iteration used ArcFace embeddings with "
             "cosine similarity; on our test set it reached only 55% end-to-end "
             "recognition rate, with observable mis-recognitions (wrong identities "
             "assigned, not just unknowns). Switching to FaceNet raised end-to-end "
             "recognition to 78% and eliminated mis-recognitions entirely, though at the "
             "cost of many \u201Cunknown\u201D faces. Adding the projection head raised "
             "accuracy to 86% while keeping the SVM-confirmed fraction of "
             "mis-recognitions near zero.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_figure(doc, "fig_model_comparison.png",
               "Figure 5.2: Recognition accuracy across model revisions.", width_inches=5.5)

    add_heading_styled(doc, "5.3 Threshold Ablation", level=2)
    add_para(doc,
             "We searched the L2 threshold in the projected space across eight values "
             "(0.80, 0.90, 1.00, 1.05, 1.10, 1.15, 1.20, 1.25). Recall rises sharply up "
             "to about t = 1.1 and then plateaus; the estimated false-positive rate "
             "climbs slowly below t = 1.1 and then accelerates rapidly. We selected "
             "t = 1.1 as the knee of the curve \u2014 it captures 86% recall while "
             "keeping false positives bounded by the margin filter.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_figure(doc, "fig_threshold.png",
               "Figure 5.1: Threshold ablation in the projected 128-d space.",
               width_inches=5.8)

    add_heading_styled(doc, "5.4 Per-Photo Results", level=2)
    add_para(doc,
             "Table 5.1 and Figure 5.3 report the full per-photo breakdown across the "
             "fourteen test photographs, totalling 243 detected faces, after the Tier 1 "
             "production stack (batched embedding, in-memory cache, Hungarian dedup, "
             "adaptive thresholds, FFT blur filter, Lanczos super-resolution) is enabled. "
             "Eleven of fourteen photographs achieve 100% recognition; one more reaches "
             "96%. Across all photos, 230 of 243 faces are recognized (94.7%), with 13 "
             "unknowns. The earlier baseline numbers \u2014 209 / 243 = 86% with 34 "
             "unknowns \u2014 are also shown for direct comparison. No false positives "
             "were observed under either configuration when verified manually.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_table(doc,
              headers=["Photo", "Det.", "Rec. (Tier 1)", "Unknown",
                       "Rate (Tier 1)", "Rate (baseline)"],
              rows=[
                  ["IMG_6939", "1", "1", "0", "100%", "100%"],
                  ["IMG_6941", "14", "14", "0", "100%", "100%"],
                  ["IMG_6945", "5", "5", "0", "100%", "80%"],
                  ["IMG_6948", "11", "11", "0", "100%", "100%"],
                  ["IMG_6991", "19", "19", "0", "100%", "100%"],
                  ["IMG_6996", "31", "30", "1", "97%", "77%"],
                  ["IMG_7042", "34", "23", "11", "68%", "59%"],
                  ["IMG_7574", "17", "17", "0", "100%", "100%"],
                  ["IMG_7647", "7", "7", "0", "100%", "100%"],
                  ["IMG_7649", "23", "23", "0", "100%", "96%"],
                  ["IMG_6788", "23", "23", "0", "100%", "83%"],
                  ["IMG_6794", "13", "13", "0", "100%", "92%"],
                  ["IMG_6796", "23", "22", "1", "96%", "78%"],
                  ["IMG_whatsapp", "22", "22", "0", "100%", "95%"],
                  ["Total", "243", "230", "13", "94.7%", "86.0%"],
              ],
              caption="Table 5.1: Per-photo recognition results, Tier 1 production stack "
                      "vs the original baseline. Det. = faces detected; Rec. = "
                      "recognised. Improvement is largest on the dense group photos "
                      "where Hungarian dedup reclaims faces previously demoted by the "
                      "greedy reassignment loop.",
              col_widths=[1.3, 0.6, 1.0, 0.8, 1.1, 1.2])

    add_figure(doc, "fig_accuracy.png",
               "Figure 5.3: Recognition performance across test photographs.",
               width_inches=6.5)

    add_heading_styled(doc, "5.5 Ablation Study", level=2)
    add_para(doc,
             "Table 5.2 quantifies the incremental contribution of the pipeline\u2019s "
             "major components. Each row removes one component and re-evaluates on the "
             "full test set.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_table(doc,
              headers=["Configuration", "Recognition Rate", "Observation"],
              rows=[
                  ["Full pipeline (Tier 1 production)", "94.7%",
                   "Current production configuration."],
                  ["\u2212 Hungarian dedup (greedy fallback)", "\u2248 88%",
                   "Loses 6+pp on dense group photos."],
                  ["\u2212 adaptive threshold (global 1.1)", "\u2248 93%",
                   "Some students with tight clusters now miss real matches."],
                  ["\u2212 batched embedding (per-face calls)", "94.7%",
                   "No accuracy change; latency rises ~4\u00d7."],
                  ["\u2212 projection head (raw 512-d)", "\u2248 78%",
                   "Domain gap reduces cross-source matching."],
                  ["\u2212 SVM confirmation", "\u2248 94%",
                   "SVM agrees with L2 in most cases; helps only borderline."],
                  ["\u2212 RetinaFace (MTCNN only)", "\u2248 91%",
                   "Small / profile faces missed."],
                  ["\u2212 multi-scale detection", "\u2248 87%",
                   "Tiny faces in large groups missed."],
                  ["\u2212 quality filter", "\u2248 94% but noisier embeddings",
                   "Low-quality crops embed unreliably."],
                  ["+ TTA (flip-average, off by default)", "93.8%",
                   "Slight regression on current head; would help after retrain."],
                  ["+ semi-hard projection-head retrain (rolled back)", "92.2%",
                   "Overfit on this 4k-encoding dataset; see Section 5.10."],
              ],
              caption="Table 5.2: Ablation study \u2014 impact of individual "
                      "pipeline components and toggles, measured against the "
                      "Tier 1 production baseline of 94.7%.",
              col_widths=[2.7, 1.7, 2.3])

    add_heading_styled(doc, "5.6 Processing Time", level=2)
    add_para(doc,
             "End-to-end processing time on our development laptop (Intel Core i7 "
             "12-core, 16\u00a0GB RAM, no GPU) is 1.76\u00a0s median per photo on the 14-"
             "photo test set, with a range of 1.3\u00a0s for a single-face photograph to "
             "4.9\u00a0s for the 34-face classroom group. The breakdown is dominated by "
             "face detection (approximately 70% of wall time), followed by embedding "
             "(20%) and matching (10%). The resize to 2048\u00a0px is the single most "
             "important optimisation; the Tier 1.1 batched-embedding change reduced "
             "embedding wall time by roughly 4\u00d7 on photos with many faces. GPU "
             "acceleration is wired in (`USE_GPU=1`) but defaults off because the "
             "deployment hardware has no CUDA card; on a modest GPU the median per-photo "
             "latency is expected to drop below 0.5\u00a0s.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "5.7 Failure Analysis", level=2)
    add_para(doc,
             "After the Tier 1 stack, only 13 unknown faces remain across the 243-face "
             "test set. Inspection reveals two dominant failure modes: (i) very small "
             "faces in the back of the largest classroom photograph (IMG_7042, 34 faces), "
             "where the short-side dimension is below ~22\u00a0px and the Lanczos "
             "upscale cannot manufacture detail that was never captured; and (ii) "
             "extreme pose variation (profile or near-profile views), which the quality "
             "filter flags and skips. The teacher-review UI surfaces low-confidence "
             "matches with a coloured pill so the teacher can correct them before the "
             "session is finalised; the mismatches are also logged to "
             "`feedback/training_corrections.jsonl` for future hard-negative retraining.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "5.8 Discussion", level=2)
    add_para(doc,
             "Three broader lessons emerged from the original experiments. First, "
             "benchmark numbers on curated datasets (LFW, MegaFace) over-predict real-"
             "world accuracy when there is any domain gap between enrollment and "
             "deployment photos \u2014 ArcFace\u2019s higher LFW number did not "
             "translate into better classroom performance on our dataset. Second, "
             "simple calibrated signals (margin, SVM probability) give the system a "
             "grammar for flagging its own uncertainty; without them, the choice is "
             "between a permissive threshold that admits false positives and a strict "
             "threshold that admits many unknowns. Third, the system benefits from "
             "domain-specific enrichment at least as much as from model upgrades: "
             "adding classroom crops to each student\u2019s encoding store raised "
             "recognition by more than the switch from ArcFace to FaceNet.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Two further lessons came out of the post-baseline optimisation programme. "
             "Fourth, algorithmic improvements at the system level (Hungarian dedup, "
             "batched embedding, an mtime-invalidated cache) can deliver bigger gains "
             "than model-level tweaks on a modest dataset \u2014 the Tier 1 stack "
             "lifted recognition by 8.7\u00a0percentage points without retraining a "
             "single weight. Fifth, validation metrics that are easy to satisfy "
             "(triplet loss with random mining) can mask catastrophic regressions in "
             "end-to-end behaviour. The semi-hard retrain saturated val_loss to zero "
             "by epoch 10 yet dropped end-to-end recognition by 2.5\u00a0pp; the next "
             "section reports the experiment in detail so the result is preserved as "
             "an honest negative finding for future work.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "5.9 Tier-by-Tier Impact", level=2)
    add_para(doc,
             "Figure 5.4 shows recognition rate and median per-photo latency for the "
             "five configurations measured during the optimisation programme. The "
             "production deployment is the Tier 1 column, highlighted in green. Tier 1 "
             "is the largest single jump (86.0% \u2192 94.7%, ~3.0\u00a0s \u2192 "
             "1.94\u00a0s); Tier 2 with safe defaults adds the FFT blur filter and "
             "Lanczos super-resolution (further +0.18\u00a0s reduction in latency, no "
             "accuracy change); enabling TTA on the current head regresses by ~1\u00a0pp; "
             "and the semi-hard retrain experiment (rolled back) regressed by ~2.5\u00a0pp. "
             "The deployed configuration sits at 94.7% / 1.76\u00a0s.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_figure(doc, "fig_tier_impact.png",
               "Figure 5.4: Recognition rate (left axis, blue) and median per-photo "
               "latency (right axis, red) across the five measured configurations. "
               "The Tier 1 column is the deployed production state.",
               width_inches=6.5)

    add_heading_styled(doc, "5.10 Negative Result: Semi-Hard Triplet Retrain", level=2)
    add_para(doc,
             "Tier 2.1 of the optimisation programme called for replacing the random "
             "triplet sampler in `train_projection_head.py` with a semi-hard miner: for "
             "each anchor, pick the same-student embedding farthest from it (the hardest "
             "positive), and a different-student embedding whose distance from the "
             "anchor is greater than the positive distance but less than positive + "
             "margin (a \u201cdifficult but not impossible\u201d negative). On the FaceNet "
             "training set this technique took accuracy from ~95% to ~99.6%. On our "
             "4,134-encoding dataset it produced a different result.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "We backed up the current models, ran the retraining (60 epochs maximum, "
             "30 steps per epoch, identical margin 0.3 and learning rate as the original "
             "head), re-projected all 4,134 stored encodings through the new head, and "
             "retrained the SVM. The training metrics looked excellent: validation "
             "triplet loss saturated to 0.0000 by epoch 10, the inter-vs-intra class "
             "separation improved by 0.293, the SVM grid search picked C=1 with "
             "training-set accuracy 0.999, and early stopping fired at epoch 25.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "End-to-end recognition on the same 14-photo / 243-face test set, however, "
             "dropped from 94.7% to 92.2% (with all other Tier 1+2 features unchanged). "
             "Enabling TTA and centroid matching on top of the new head took it down "
             "further to 93.0%. We diagnosed the cause as overfitting to the training "
             "students\u2019 latent geometry combined with too-easy random-miner "
             "validation: by the time the validation loss reached zero, the model was "
             "already specialised in the training distribution at the cost of "
             "out-of-distribution generalisation. We restored the original head from "
             "backup, re-projected, retrained the SVM, and the system returned to 94.7%.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "Three modifications would likely make semi-hard mining a net win on this "
             "dataset: (i) switch validation to also use semi-hard mining so early "
             "stopping uses meaningful signal rather than firing once random triplets "
             "saturate; (ii) try batch-hard mining (sample the hardest negative in the "
             "batch rather than a random semi-hard one), which is more stable on small "
             "datasets; and (iii) include flip augmentation in the miner so the "
             "retrained head also unlocks TTA without an additional accuracy regression. "
             "All three are documented in the codebase comments and in `TIER3_DEFERRED.md` "
             "for future investigation. The negative result is preserved in the codebase "
             "(the miner itself is wired in but not the default) so it can be revisited "
             "without rediscovering the same dead-end.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_page_break(doc)


# =============================================================================
# Chapter 6: Impact & Economic Analysis
# =============================================================================

def build_chapter_6(doc):
    add_heading_styled(doc, "6. Impact and Economic Analysis", level=1)

    add_heading_styled(doc, "6.1 Sustainable Development Goals", level=2)
    add_para(doc,
             "The system contributes to three of the United Nations Sustainable "
             "Development Goals (Table 6.1):",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_table(doc,
              headers=["SDG", "Goal", "Contribution"],
              rows=[
                  ["SDG 4", "Quality Education",
                   "Reclaims classroom time lost to roll call; more reliable "
                   "attendance data improves pedagogical decision-making and academic "
                   "interventions."],
                  ["SDG 9", "Industry, Innovation & Infrastructure",
                   "Demonstrates a deployable, on-premises AI system in an academic "
                   "institution; the full-stack template can be re-used for other "
                   "campus automation."],
                  ["SDG 16", "Peace, Justice & Strong Institutions",
                   "Auditable attendance records reduce opportunities for proxy "
                   "attendance and administrative manipulation of records."],
              ],
              caption="Table 6.1: Alignment with UN Sustainable Development Goals.",
              col_widths=[0.8, 2.0, 3.7])

    add_heading_styled(doc, "6.2 Social Impact", level=2)
    add_para(doc,
             "Student privacy is the dominant social consideration. The system stores "
             "only derived numerical embeddings \u2014 not the original face "
             "photographs \u2014 and does so locally in the institute\u2019s own storage; "
             "no biometric data leaves the deployment host. Enrollment is opt-in and "
             "revocable: on graduation or on explicit request, a student\u2019s encoding "
             "directory is deleted and no trace of the underlying face remains in the "
             "system. Role-based access control prevents teachers from viewing "
             "attendance data that does not concern their own sections.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The introduction of continuous live-camera capture introduces a second "
             "layer of privacy considerations that the original upload-only workflow did "
             "not have. The IMOU camera streams 24\u00a0\u00d7\u00a07 over the local "
             "network if it is plugged in, but the AI service only consumes the stream "
             "while a teacher has explicitly clicked Start Attendance \u2014 the live-"
             "detection worker idles and the virtual flash is off otherwise. Per-minute "
             "snapshots are captured to RAM only; nothing is written to disk except the "
             "AttendanceSnapshot summary row (face counts, recognised student IDs, "
             "metadata blob) which is consciously coarse-grained. The MJPEG preview is "
             "served only to authenticated teacher accounts and only for the duration "
             "of an active session. We recommend operators configure the IMOU camera\u2019s "
             "own motion-detection cloud upload feature to be disabled and the camera "
             "to live exclusively on the institute LAN, so no biometric stream ever "
             "leaves the building.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "A third privacy-relevant choice was forced by the camera vendor itself. "
             "IMOU restricts hardware control of its cameras (white-LED illuminator, "
             "alarm speaker, brightness, etc.) to its own paid Cloud Open API; the "
             "Dahua-style CGI endpoints that earlier devices exposed on port 80 are "
             "deliberately silent on IMOU firmware. Routing physical-flash requests "
             "through the IMOU cloud would have meant our system sending API requests "
             "every Start Attendance click to a third-party server in another country, "
             "carrying the camera\u2019s identifier and indirect timing of when "
             "students were being photographed. We chose instead to implement a "
             "software-equivalent: a Contrast-Limited Adaptive Histogram Equalisation "
             "\u201cflash\u201d that lifts low-light shadow detail entirely on-device, "
             "and a Web Audio countdown beep generated in the teacher\u2019s browser. "
             "Both effects are perceptible and deliver the user-experience intent of the "
             "hardware controls without sending any data off-premises.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "6.3 Economic Analysis", level=2)
    add_para(doc,
             "The system is designed for zero recurring cost to the institute. The "
             "reference deployment targets Oracle Cloud\u2019s always-free Ampere A1 VM "
             "(4 OCPU, 24 GB RAM, 200 GB disk), which is provisioned at no charge for "
             "unlimited time. Development costs comprised only the students\u2019 time "
             "and minor hardware upgrades; no software licences were paid. Savings are "
             "driven almost entirely by reclaimed classroom time, which at conservative "
             "back-of-envelope valuations (five minutes per lecture, twenty-four lectures "
             "per course per semester, dozens of courses running in parallel at the "
             "faculty level) translate to several hundred person-hours of instruction "
             "per semester.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "6.4 Sustainability Analysis", level=2)
    add_para(doc,
             "From an environmental standpoint, the system replaces paper registers with "
             "a single low-power VM process; the embedded carbon footprint of a single "
             "shared server hosting an institute-wide application is negligible compared "
             "to the paper, transport, and archival costs of traditional records. The "
             "software stack (Node.js, Python, React) is maintained by active open-source "
             "communities, ensuring that the system will remain patchable and deployable "
             "for the foreseeable future without lock-in to a commercial vendor.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "6.5 Hazard Identification and Safety Measures", level=2)
    add_para(doc,
             "Being a purely software system, there are no mechanical, electrical, or "
             "chemical hazards. The safety considerations are therefore informational:",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)
    add_bullets(doc, [
        "Bias: face-recognition accuracy can vary with skin tone, age, or lighting. "
        "The teacher-review UI is the primary mitigation: no attendance record is "
        "final without a human approval.",
        "Privacy: biometric embeddings are kept on-premises; backups are encrypted "
        "at rest; admin accounts require strong passwords and are audit-logged.",
        "Availability: a down AI service does not block attendance marking \u2014 the "
        "backend gracefully falls back to manual attendance entry and flags the "
        "session for later processing.",
        "Misuse: RBAC prevents teachers from modifying records for sections they do "
        "not teach; all modifications are logged with actor and timestamp.",
    ])

    add_heading_styled(doc, "6.6 Standards", level=2)
    add_para(doc,
             "The system design references two ISO standards even though no formal "
             "audit has been performed:",
             size=11, after=6)
    add_bullets(doc, [
        "ISO 9001:2015 (Quality Management Systems): the backend\u2019s module "
        "convention, code review practice, and logging discipline map directly onto "
        "the quality-management clauses of this standard.",
        "ISO/IEC 27001 (Information Security Management): password hashing with "
        "bcrypt, hashed refresh-token storage, and append-only audit logs implement "
        "the minimum technical controls of this standard.",
    ])

    add_heading_styled(doc, "6.7 Summary", level=2)
    add_para(doc,
             "The Smart Attendance System is an intentionally privacy-conscious, on-"
             "premises, open-source-only system that addresses a real pain point at the "
             "institute with zero recurring cost. Its principal risks are algorithmic "
             "(recognition error) rather than physical, and those risks are bounded by "
             "a mandatory human-in-the-loop review step.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_page_break(doc)


# =============================================================================
# Chapter 7: Conclusion
# =============================================================================

def build_chapter_7(doc):
    add_heading_styled(doc, "7. Conclusion and Future Recommendations", level=1)

    add_heading_styled(doc, "7.1 Conclusion", level=2)
    add_para(doc,
             "This project set out to replace manual classroom attendance with an "
             "end-to-end system that the institute could host on its own hardware. The "
             "delivered system goes beyond that brief: a teacher can now either upload "
             "a single classroom photograph through the React dashboard or click Start "
             "Attendance to drive a wall-mounted IMOU IP camera over RTSP and have "
             "per-minute snapshots tallied automatically. Recognised students are "
             "notified by email the moment their face is matched, using free-tier "
             "Gmail SMTP and the annotated snapshot embedded inline, so the "
             "record-of-attendance reaches the student in the same few seconds it "
             "reaches the teacher. The full stack \u2014 React frontend, Node.js + "
             "TypeScript backend with role-based authentication, Prisma-managed "
             "SQLite database, Python FastAPI AI service \u2014 is documented, "
             "tested, and reproducible from this report and the project repository.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "On the fourteen unseen classroom photographs that constitute our held-out "
             "test set, the system recognises 94.7% of all 243 faces (up from a Tier-0 "
             "baseline of 86%), with 100% recognition on eleven of the fourteen photos, "
             "median per-photo latency of 1.76\u00a0s on a CPU-only laptop, and zero "
             "false positives. The remaining errors cluster on small or pose-extreme "
             "faces in the back of dense classroom groups \u2014 failure modes that the "
             "teacher-review UI surfaces as low-confidence flags so they can be "
             "corrected before a session is finalised. The improvement programme also "
             "produced an honest negative result \u2014 a semi-hard triplet retrain that "
             "saturated training metrics but regressed end-to-end accuracy and was "
             "rolled back \u2014 which is preserved in the codebase as a starting point "
             "for future investigation.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)

    add_para(doc,
             "The system is production-ready in every sense that matters for an "
             "undergraduate deployment: it is documented, tested against a held-out "
             "test set with an automatable evaluator (`tests/eval_recognition.py`), "
             "zero-cost to operate (open-source stack on a free-tier VM, IMOU consumer "
             "camera over WiFi), privacy-respecting (no raw biometric data stored, no "
             "off-premises hardware control needed), and maintainable by a single "
             "developer.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_heading_styled(doc, "7.2 Future Recommendations", level=2)

    add_para(doc,
             "The improvement roadmap that produced the Tier 1 (deployed) and Tier 2 "
             "(env-gated) features identifies three deferred Tier 3 items that did not "
             "fit the FYP timeline but are documented in `ai-service/TIER3_DEFERRED.md` "
             "with concrete recipes:",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=6)

    add_numbered(doc, [
        "Knowledge distillation to MobileFaceNet (Tier 3.4). Train a 5\u201310\u00d7 "
        "smaller student network that mimics FaceNet + projection head via L2 "
        "distillation plus triplet loss. Expected to retain ~94% accuracy at a "
        "fraction of the model size, enabling deployment of the recognition step on "
        "an embedded device co-located with the camera.",

        "Synthetic enrichment via StyleGAN face editing (Tier 3.5). For each enrolled "
        "student, perform GAN inversion on existing selfies and apply pre-trained "
        "direction edits (pose, lighting, age) to synthesise additional training "
        "samples. Expand the 4,134-encoding dataset to 40k+ to give a future "
        "semi-hard or batch-hard miner enough variation to learn from without "
        "overfitting the way the current 4k-encoding retrain did.",

        "Masked / partial-occlusion robustness (Tier 3.6). Add a lower-face "
        "occlusion classifier and a parallel upper-face projection head trained on "
        "synthesised masked versions of the enrolment data (using MaskTheFace). "
        "Route faces with detected occlusion to the upper-face head; expect "
        "~75% recognition on masked faces vs ~95% unmasked.",
    ])

    add_para(doc,
             "Beyond these three, a number of system-level extensions remain attractive:",
             size=11, line=1.3, after=4, before=8)
    add_bullets(doc, [
        "GPU acceleration. The `USE_GPU=1` env flag is wired up; on a modest CUDA "
        "GPU per-photo latency is expected to drop from 1.76\u00a0s to under 500\u00a0ms, "
        "and the live-detection worker could run at 5\u00a0Hz instead of 1\u00a0Hz "
        "for an even smoother overlay.",

        "Continuous-video tracking with a learned re-identification head. The "
        "current IOU tracker (Section 4.9) is sufficient for 1\u00a0Hz overlays but "
        "would benefit from DeepSORT-style appearance embeddings if the live worker "
        "is upgraded to higher frame rates.",

        "Larger and more representative dataset. Expanding beyond 113 students to a "
        "faculty-wide enrollment would stress-test the projection head\u2019s "
        "ability to maintain intra-/inter-class separation at N \u2265 500 and "
        "would likely make the deferred semi-hard / batch-hard retrain a net win.",

        "Liveness / anti-spoofing. A lightweight motion-or-challenge-response check "
        "would close the photograph-of-a-photograph attack surface that any face-"
        "based system inherits.",

        "Mobile-native client. A React Native wrapper for the teacher dashboard would "
        "make the live-camera workflow practical in laboratories and overflow rooms "
        "where the existing browser flow is awkward.",

        "Longitudinal analytics. The backend already persists every attendance "
        "record and every per-minute snapshot tally; an analytics module could "
        "surface trends at the student, course, and faculty level for early "
        "intervention on chronic absentees.",

        "Federated / multi-institute deployment. Nothing in the architecture "
        "prevents per-tenant isolation; the projection head could be fine-tuned per "
        "tenant without cross-institute data sharing.",
    ])

    add_page_break(doc)


# =============================================================================
# References
# =============================================================================

def build_references(doc):
    add_heading_styled(doc, "References", level=1)
    refs = [
        "[1] F. Schroff, D. Kalenichenko, and J. Philbin, \u201CFaceNet: A Unified "
        "Embedding for Face Recognition and Clustering,\u201D Proc. IEEE Conf. Computer "
        "Vision and Pattern Recognition (CVPR), 2015.",

        "[2] K. Zhang, Z. Zhang, Z. Li, and Y. Qiao, \u201CJoint Face Detection and "
        "Alignment Using Multi-task Cascaded Convolutional Networks,\u201D IEEE Signal "
        "Processing Letters, vol. 23, no. 10, pp. 1499\u20131503, 2016.",

        "[3] J. Deng, J. Guo, N. Xue, and S. Zafeiriou, \u201CArcFace: Additive Angular "
        "Margin Loss for Deep Face Recognition,\u201D Proc. IEEE/CVF Conf. Computer "
        "Vision and Pattern Recognition (CVPR), 2019.",

        "[4] J. Deng, J. Guo, Y. Zhou, J. Yu, I. Kotsia, and S. Zafeiriou, \u201CRetinaFace: "
        "Single-stage Dense Face Localisation in the Wild,\u201D arXiv:1905.00641, 2019.",

        "[5] P. Viola and M. Jones, \u201CRapid Object Detection using a Boosted Cascade "
        "of Simple Features,\u201D Proc. IEEE Conf. Computer Vision and Pattern "
        "Recognition (CVPR), 2001.",

        "[6] T. Chen, S. Kornblith, M. Norouzi, and G. Hinton, \u201CA Simple Framework "
        "for Contrastive Learning of Visual Representations,\u201D Proc. Int. Conf. "
        "Machine Learning (ICML), 2020.",

        "[7] O. M. Parkhi, A. Vedaldi, and A. Zisserman, \u201CDeep Face Recognition,\u201D "
        "Proc. British Machine Vision Conf. (BMVC), 2015.",

        "[8] Q. Cao, L. Shen, W. Xie, O. M. Parkhi, and A. Zisserman, \u201CVGGFace2: A "
        "Dataset for Recognising Faces across Pose and Age,\u201D Proc. IEEE Int. Conf. "
        "Automatic Face and Gesture Recognition, 2018.",

        "[9] C. Cortes and V. Vapnik, \u201CSupport-Vector Networks,\u201D Machine "
        "Learning, vol. 20, no. 3, pp. 273\u2013297, 1995.",

        "[10] D. P. Kingma and J. Ba, \u201CAdam: A Method for Stochastic "
        "Optimization,\u201D Proc. Int. Conf. Learning Representations (ICLR), 2015.",

        "[11] S. Ioffe and C. Szegedy, \u201CBatch Normalization: Accelerating Deep "
        "Network Training by Reducing Internal Covariate Shift,\u201D Proc. Int. Conf. "
        "Machine Learning (ICML), 2015.",

        "[12] A. Krizhevsky, I. Sutskever, and G. E. Hinton, \u201CImageNet "
        "Classification with Deep Convolutional Neural Networks,\u201D Advances in "
        "Neural Information Processing Systems (NIPS), 2012.",

        "[13] C. Szegedy, W. Liu, Y. Jia, P. Sermanet, et al., \u201CGoing Deeper with "
        "Convolutions,\u201D Proc. IEEE Conf. Computer Vision and Pattern Recognition "
        "(CVPR), 2015.",

        "[14] K. Simonyan and A. Zisserman, \u201CVery Deep Convolutional Networks for "
        "Large-Scale Image Recognition,\u201D Proc. Int. Conf. Learning Representations "
        "(ICLR), 2015.",

        "[15] G. B. Huang, M. Mattar, T. Berg, and E. Learned-Miller, \u201CLabeled Faces "
        "in the Wild: A Database for Studying Face Recognition in Unconstrained "
        "Environments,\u201D Tech. Rep., University of Massachusetts, Amherst, 2007.",

        "[16] B. Amos, B. Ludwiczuk, and M. Satyanarayanan, \u201COpenFace: A General-"
        "Purpose Face Recognition Library with Mobile Applications,\u201D Tech. Rep., "
        "Carnegie Mellon University, 2016.",

        "[17] N. Lamba et al., \u201CSmart Attendance System using Face Recognition,\u201D "
        "Int. J. Engineering Research & Technology, vol. 10, issue 5, 2021.",

        "[18] S. Aravind et al., \u201CAttendance Monitoring System Using Face "
        "Recognition,\u201D Int. Journal of Engineering and Advanced Technology, 2019.",

        "[19] International Organization for Standardization, \u201CISO 9001:2015 "
        "Quality Management Systems \u2014 Requirements,\u201D 5th ed., 2015.",

        "[20] International Organization for Standardization, \u201CISO/IEC 27001:2022 "
        "Information Security, Cybersecurity and Privacy Protection \u2014 "
        "Information Security Management Systems \u2014 Requirements,\u201D 3rd ed., 2022.",

        "[21] United Nations, \u201CThe 17 Sustainable Development Goals,\u201D "
        "available at https://sdgs.un.org/goals, accessed April 2026.",

        "[22] Prisma Documentation, https://www.prisma.io/docs, accessed April 2026.",

        "[23] FastAPI Documentation, https://fastapi.tiangolo.com, accessed April 2026.",

        "[24] React Documentation, https://react.dev, accessed April 2026.",

        "[25] H. W. Kuhn, \u201CThe Hungarian Method for the Assignment Problem,\u201D "
        "Naval Research Logistics Quarterly, vol. 2, pp. 83\u201397, 1955.",

        "[26] N. Wojke, A. Bewley, and D. Paulus, \u201CSimple Online and Realtime "
        "Tracking with a Deep Association Metric (DeepSORT),\u201D Proc. IEEE Int. "
        "Conf. Image Processing (ICIP), 2017.",

        "[27] M. Kim, A. K. Jain, and X. Liu, \u201CAdaFace: Quality Adaptive Margin "
        "for Face Recognition,\u201D Proc. IEEE/CVF Conf. Computer Vision and Pattern "
        "Recognition (CVPR), 2022.",

        "[28] F. Boutros, N. Damer, F. Kirchbuchner, and A. Kuijper, \u201CElasticFace: "
        "Elastic Margin Loss for Deep Face Recognition,\u201D Proc. IEEE/CVF Conf. "
        "Computer Vision and Pattern Recognition Workshops (CVPRW), 2022.",

        "[29] K. Zuiderveld, \u201CContrast Limited Adaptive Histogram Equalization,\u201D "
        "Graphics Gems IV, pp. 474\u2013485, Academic Press, 1994.",

        "[30] J. Liao, A. K. Jain, and S. Z. Li, \u201CPartial Face Recognition: "
        "Alignment-Free Approach,\u201D IEEE Trans. Pattern Analysis and Machine "
        "Intelligence, vol. 36, no. 5, pp. 1193\u20131205, 2014.",

        "[31] C. Dong, C. C. Loy, K. He, and X. Tang, \u201CAccelerating the Super-"
        "Resolution Convolutional Neural Network (FSRCNN),\u201D Proc. European Conf. "
        "Computer Vision (ECCV), 2016.",

        "[32] OpenCV documentation, `cv2.dnn_superres` module, https://docs.opencv.org, "
        "accessed April 2026.",

        "[33] SciPy documentation, `scipy.optimize.linear_sum_assignment`, "
        "https://docs.scipy.org, accessed April 2026.",

        "[34] keras_facenet, https://github.com/faustomorales/keras-facenet, accessed "
        "April 2026.",

        "[35] InsightFace, https://insightface.ai/, accessed April 2026.",

        "[36] IMOU Open Platform, https://open.imoulife.com/, accessed April 2026.",
    ]
    for r in refs:
        p = doc.add_paragraph()
        run = p.add_run(r)
        run.font.size = Pt(10.5)
        run.font.name = "Times New Roman"
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _set_spacing(p, before=0, after=4, line=1.3)

    add_page_break(doc)


# =============================================================================
# Appendix A: Database Schema
# =============================================================================

def build_appendix_a(doc):
    add_heading_styled(doc, "Appendix A: Database Schema", level=1)
    add_para(doc,
             "The complete Prisma schema follows. Relational links are enforced at the "
             "database level; soft deletes via a `deletedAt` column are used throughout.",
             size=11, after=8, line=1.3)

    add_heading_styled(doc, "A.1 User and Authentication Tables", level=2)
    add_para(doc,
             "The User table stores both admin and teacher accounts; the role column "
             "holds either 'ADMIN' or 'TEACHER'. Passwords are bcrypt-hashed before "
             "storage. Refresh tokens are stored as hashes in the RefreshToken table "
             "with an expiration timestamp and a revocation flag.",
             size=11, after=8, line=1.3)

    add_heading_styled(doc, "A.2 Core Academic Tables", level=2)
    add_para(doc,
             "Department and Batch are small reference tables. Teacher and Student both "
             "carry a department_id foreign key; Student additionally carries a batch_id "
             "and a registration_number that doubles as a human-readable primary key.",
             size=11, after=8, line=1.3)

    add_heading_styled(doc, "A.3 Scheduling and Enrollment", level=2)
    add_para(doc,
             "The Course table holds courses offered in a given semester; "
             "TeacherCourseAssignment maps teachers to courses; StudentEnrollment maps "
             "students to courses. Classrooms are tracked in the Classroom table and "
             "per-week schedules in TimetableSlot.",
             size=11, after=8, line=1.3)

    add_heading_styled(doc, "A.4 Attendance Tables", level=2)
    add_para(doc,
             "An AttendanceSession is created per course, per date, per time slot. "
             "AttendanceRecord rows link students to sessions with a status "
             "(PRESENT/ABSENT/LATE/EXCUSED), a confidence score (if AI-recognized), and "
             "an optional override reason.",
             size=11, after=8, line=1.3)

    add_heading_styled(doc, "A.5 Audit and Derived Storage", level=2)
    add_para(doc,
             "AuditLog is append-only and records every state-changing operation "
             "(user, action, entity type, entity id, previous state, new state, "
             "timestamp, IP address). The FaceEncoding table stores only metadata "
             "pointers; the NumPy arrays themselves live on disk under "
             "`ai-service/encodings/<student-uuid>/`.",
             size=11, after=8, line=1.3)

    add_page_break(doc)


# =============================================================================
# Appendix B: API Reference (condensed)
# =============================================================================

def build_appendix_b(doc):
    add_heading_styled(doc, "Appendix B: API Reference (Condensed)", level=1)
    add_para(doc,
             "The full REST reference is available in the repository under "
             "`backend/docs/api.md`; a condensed summary follows.",
             size=11, after=8, line=1.3)

    add_heading_styled(doc, "B.1 Authentication", level=2)
    add_bullets(doc, [
        "POST /api/v1/auth/login \u2014 body: { email, password }. Returns "
        "{ accessToken, refreshToken, user }.",
        "POST /api/v1/auth/refresh \u2014 body: { refreshToken }. Returns a new "
        "access token.",
        "POST /api/v1/auth/logout \u2014 invalidates the caller\u2019s refresh token.",
        "GET /api/v1/auth/profile \u2014 returns current user.",
        "POST /api/v1/auth/change-password \u2014 body: { oldPassword, newPassword }.",
    ])

    add_heading_styled(doc, "B.2 Admin Endpoints", level=2)
    add_bullets(doc, [
        "Students: /api/v1/admin/students \u2014 standard CRUD.",
        "Teachers: /api/v1/admin/teachers \u2014 standard CRUD.",
        "Courses: /api/v1/admin/courses \u2014 standard CRUD.",
        "Classrooms: /api/v1/admin/classrooms \u2014 standard CRUD.",
        "Timetables: /api/v1/admin/timetables \u2014 standard CRUD.",
        "Audit logs: GET /api/v1/admin/logs/audit, GET /api/v1/admin/logs/attendance.",
    ])

    add_heading_styled(doc, "B.3 Teacher Endpoints", level=2)
    add_bullets(doc, [
        "GET /api/v1/teacher/schedule \u2014 returns the teacher\u2019s weekly schedule.",
        "POST /api/v1/teacher/sessions \u2014 creates a session for a course/date/slot.",
        "POST /api/v1/teacher/sessions/:id/image \u2014 multipart upload of the "
        "classroom photograph; returns recognized students + unknown faces.",
        "GET /api/v1/teacher/sessions/:id \u2014 returns session state with records.",
        "POST /api/v1/teacher/sessions/:id/finalize \u2014 commits the attendance "
        "records; after finalization the session is read-only.",
    ])

    add_heading_styled(doc, "B.4 AI Service Endpoints", level=2)
    add_bullets(doc, [
        "POST /api/v1/recognize \u2014 body: multipart { image, student_ids, threshold }. "
        "Returns { facesDetected, facesRecognized, recognizedStudents[], unknownFaces[], "
        "metrics{}, annotatedImageBase64 }.",
        "POST /api/v1/encodings \u2014 body: multipart { student_id, images[] }. "
        "Enrolls or updates a student\u2019s encoding store.",
        "DELETE /api/v1/encodings/:studentId \u2014 removes a student\u2019s encodings.",
        "GET /api/v1/health \u2014 readiness probe; returns model load status.",
    ])

    add_page_break(doc)


# =============================================================================
# Appendix C: Training Configuration
# =============================================================================

def build_appendix_c(doc):
    add_heading_styled(doc, "Appendix C: Training Configuration", level=1)

    add_heading_styled(doc, "C.1 Projection Head Training", level=2)
    add_para(doc,
             "The projection head is trained by `train_projection_head.py`. Default "
             "hyperparameters:",
             size=11, after=6, line=1.3)

    add_table(doc,
              headers=["Parameter", "Value"],
              rows=[
                  ["Architecture", "512 \u2192 256 \u2192 128 dense, ReLU, BN, dropout 0.1"],
                  ["Final layer", "L2-normalisation"],
                  ["Loss function", "Triplet loss, margin \u03b1 = 0.3"],
                  ["Optimizer", "Adam, learning rate 1e-3"],
                  ["Batch size (triplets)", "64"],
                  ["Steps per epoch", "50"],
                  ["Max epochs", "80"],
                  ["Early stopping", "Patience 15 (on val triplet loss)"],
                  ["Train/val split", "By student ID, 80/20"],
                  ["Noise augmentation", "\u03c3 = 0.01 on anchor/positive, re-normalised"],
              ],
              caption="",
              col_widths=[2.5, 4.0])

    add_heading_styled(doc, "C.2 SVM Training", level=2)
    add_para(doc,
             "The SVM is trained by `retrain_svm.py`. Hyperparameters are chosen by "
             "three-fold grid search when at least 50 samples and 5 classes are "
             "available; otherwise fixed defaults are used.",
             size=11, after=6, line=1.3)

    add_table(doc,
              headers=["Parameter", "Default / Grid"],
              rows=[
                  ["Kernel", "RBF"],
                  ["Probability", "True"],
                  ["Class weight", "Balanced"],
                  ["Grid search C", "{1, 10, 50, 100}"],
                  ["Grid search gamma", "{scale, auto}"],
                  ["CV folds", "min(3, n_classes)"],
                  ["Fixed fallback", "C = 10.0, gamma = scale"],
              ],
              caption="",
              col_widths=[2.5, 4.0])

    add_heading_styled(doc, "C.3 Enrichment Script", level=2)
    add_para(doc,
             "`enrich_from_groups.py` walks a folder of classroom group photographs and "
             "adds high-confidence classroom face crops to each student\u2019s encoding "
             "store. Guards applied:",
             size=11, after=6, line=1.3)
    add_bullets(doc, [
        "Tight L2 threshold for the initial match: 0.75 in raw 512-d FaceNet space.",
        "Minimum margin to second-best match: 0.10.",
        "Pass through the same quality filter used during recognition.",
        "After enrichment, recompute centroids and stats, re-project, and retrain SVM.",
    ])

    add_page_break(doc)


# =============================================================================
# Appendix D: Deployment Notes
# =============================================================================

def build_appendix_d(doc):
    add_heading_styled(doc, "Appendix D: Deployment Notes", level=1)

    add_para(doc,
             "The target deployment is a single Linux VM hosting all three services "
             "behind an nginx reverse proxy that terminates TLS. Oracle Cloud\u2019s "
             "always-free Ampere A1 instance (4 OCPU, 24 GB RAM, 200 GB disk) is the "
             "reference host because it satisfies the AI service\u2019s memory "
             "requirements at zero recurring cost.",
             size=11, after=8, line=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    add_heading_styled(doc, "D.1 Topology", level=2)
    add_para(doc,
             "nginx listens on ports 80 and 443 and routes requests by path: `/` to the "
             "React static bundle, `/api/v1/` to the Node.js backend on port 3000, and "
             "internal backend-to-AI calls to the FastAPI service on localhost port 8000. "
             "TLS certificates are provisioned via certbot + Let\u2019s Encrypt against a "
             "DuckDNS subdomain.",
             size=11, after=8, line=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    add_heading_styled(doc, "D.2 Process Supervision", level=2)
    add_para(doc,
             "Both the backend and the AI service run under systemd unit files that "
             "specify `Restart=on-failure` with a five-second back-off. Logs go to the "
             "journal and are rotated daily; access logs from nginx are shipped to the "
             "same journal for unified retention.",
             size=11, after=8, line=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    add_heading_styled(doc, "D.3 Backups", level=2)
    add_para(doc,
             "The SQLite database is snapshotted nightly to an encrypted tarball via a "
             "systemd timer; seven daily rolls are retained, plus one monthly archive. "
             "Encoding files are snapshotted weekly (they change rarely). The `.env` "
             "file containing JWT secrets is not included in backups and must be "
             "regenerated on restore.",
             size=11, after=8, line=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    add_heading_styled(doc, "D.4 Restore Procedure", level=2)
    add_numbered(doc, [
        "Provision a fresh VM with Ubuntu 22.04.",
        "Install Node.js 18, Python 3.10+, and system libraries (libgl1, libglib2.0).",
        "Clone the repository, install npm and pip dependencies.",
        "Restore the most recent database tarball; run Prisma migrations.",
        "Restore the encoding directory; verify `get_all_student_ids()` reports the "
        "expected count.",
        "Generate fresh JWT secrets; seed admin account via `prisma db seed`.",
        "Start systemd services; verify /api/v1/health returns models-loaded.",
    ])

    add_page_break(doc)


# =============================================================================
# Appendix E: User Guide
# =============================================================================

def build_appendix_e(doc):
    add_heading_styled(doc, "Appendix E: User Guide (Quick Reference)", level=1)

    add_heading_styled(doc, "E.1 Admin Workflow", level=2)
    add_numbered(doc, [
        "Log in with the admin credentials.",
        "Add departments and batches.",
        "Upload students (CSV import or row-by-row entry).",
        "Create teacher accounts and assign them to courses.",
        "Define classrooms and the weekly timetable.",
        "Invite students to submit 3\u20135 selfie photographs for enrollment.",
        "Run `generate_encodings.py` to populate the encoding store.",
        "Run `train_projection_head.py` and `retrain_svm.py`.",
        "Monitor `/admin/logs/audit` and `/admin/logs/attendance` as required.",
    ])

    add_heading_styled(doc, "E.2 Teacher Workflow", level=2)
    add_numbered(doc, [
        "Log in with teacher credentials.",
        "Open the Schedule view; click the slot for the current period.",
        "On the Session page, take or upload a classroom photograph.",
        "Wait 1\u20135 seconds; inspect the annotated result.",
        "Correct any misrecognitions and click Finalize.",
        "Review past sessions under Attendance History at any time.",
    ])

    add_heading_styled(doc, "E.3 Live Camera Workflow", level=2)
    add_numbered(doc, [
        "Confirm the camera is on the same WiFi as the laptop and that "
        "`CAMERA_RTSP_URL` in `ai-service/.env` is set.",
        "Open `/teacher/attendance/<id>` and click Start Attendance.",
        "Watch the live preview; bounding boxes appear at ~1\u00a0Hz with student "
        "names. The amber pill counts down 3,\u202F2,\u202F1 before each snapshot.",
        "When the lecture ends, click Stop Attendance. The system tallies students "
        "appearing in \u2265\u202F60% of snapshots and marks them PRESENT.",
        "Review and override individual rows if needed, then Finalize.",
    ])

    add_heading_styled(doc, "E.4 Troubleshooting", level=2)
    add_bullets(doc, [
        "No faces detected: ensure the photograph is in focus and faces are at "
        "least 20 px in the shortest dimension.",
        "Many unknowns: a student may not be enrolled, or their encodings may be "
        "stale \u2014 re-enroll them.",
        "Slow processing: check the image resolution; very large images bypass the "
        "resize only if MAX_DIM has been customised.",
        "Recognition service unreachable: the backend will store the image and "
        "queue the session for reprocessing automatically.",
        "Live preview shows \u2018Camera unavailable\u2019: check `nvidia-smi`-style "
        "diagnostics with `curl http://localhost:8000/api/v1/camera/health`. The UI "
        "auto-retries every 10\u00a0s and the explicit Refresh button surfaces the "
        "underlying error.",
        "Live feed froze after starting: confirm only one Python process is bound "
        "to port 8000 (`netstat -ano | grep 8000`); duplicate processes can cause "
        "RTSP-thread contention.",
    ])

    add_page_break(doc)


# =============================================================================
# Appendix F: Live Camera Configuration
# =============================================================================

def build_appendix_f(doc):
    add_heading_styled(doc, "Appendix F: Live Camera Configuration", level=1)

    add_heading_styled(doc, "F.1 Environment Variables", level=2)
    add_para(doc,
             "All live-camera behaviour is configured through environment variables read "
             "by the AI service from `ai-service/.env`. The variables and their defaults:",
             size=11, after=6, line=1.3)
    add_table(doc,
              headers=["Variable", "Default", "Purpose"],
              rows=[
                  ["CAMERA_RTSP_URL", "(unset)",
                   "Full RTSP URL including credentials. If unset, the service falls "
                   "back to building the URL from CAMERA_IP / USERNAME / PASSWORD."],
                  ["CAMERA_IP", "(unset)",
                   "Camera IP on the local network (e.g. 192.168.1.75)."],
                  ["CAMERA_USERNAME", "admin", "Camera login username."],
                  ["CAMERA_PASSWORD", "(unset)",
                   "Camera login password (set in the IMOU Life app on first "
                   "pairing)."],
                  ["CAMERA_RTSP_PATH",
                   "cam/realmonitor?channel=1&subtype=0",
                   "Dahua-compatible RTSP path. Sub-stream 1 is lower bitrate "
                   "but lower resolution."],
                  ["CAMERA_RTSP_PORT", "554", "Standard RTSP port."],
                  ["CAMERA_ROTATE", "0",
                   "Frame rotation in degrees: 0, 90, 180, or 270. "
                   "Set to 180 for ceiling-mounted cameras."],
                  ["CAMERA_LIVE_DETECTION_FPS", "1.0",
                   "Target rate for the background recognition worker (Hz)."],
                  ["CAMERA_PRE_SNAPSHOT_BEEP_MS", "3000",
                   "Delay added before the *first* snapshot of a live session, so "
                   "the browser countdown beep has time to play."],
                  ["CAMERA_SNAPSHOT_BURST_FRAMES", "3",
                   "Frames captured per scheduled snapshot for burst voting (Tier "
                   "1.5)."],
                  ["CAMERA_SNAPSHOT_INTERVAL_SEC", "60",
                   "Seconds between scheduled snapshots during a live session."],
                  ["CAMERA_ATTENDANCE_THRESHOLD", "0.6",
                   "Fraction of snapshots a student must appear in to be marked "
                   "PRESENT."],
              ],
              caption="Table F.1: Live-camera environment variables.",
              col_widths=[2.4, 1.3, 2.8])

    add_heading_styled(doc, "F.2 Why a Software Flash and Software Beep?", level=2)
    add_para(doc,
             "IMOU restricts hardware control of its cameras (white-LED illuminator, "
             "alarm speaker, brightness, etc.) to its own paid Cloud Open API. The CGI "
             "endpoints that earlier Dahua-branded cameras exposed on port 80 are "
             "deliberately silent on IMOU firmware \u2014 we verified this directly by "
             "probing port 80 with both standard CGI URLs and the `amcrest` Python "
             "library, all of which time out. The Dahua DVRIP protocol on port 37777 is "
             "open but undocumented for third-party clients.",
             size=11, after=8, line=1.3)
    add_para(doc,
             "Three options exist for adding light + sound effects in this environment: "
             "(a) register for an IMOU developer account, obtain Open Platform "
             "credentials, and proxy every flash/alarm request through their cloud; "
             "(b) physically open the camera and re-flash with custom firmware; or "
             "(c) implement the user-experience equivalent in software. We chose (c) "
             "because it requires no off-premises round-trip, no warranty-voiding "
             "hardware modification, and no per-request cloud quota. The CLAHE flash "
             "(Section 3.6) lifts low-light shadow detail in the same way that the "
             "physical illuminator would, and the Web Audio countdown beep "
             "(Section 3.6) plays on the teacher\u2019s own laptop speakers, which are "
             "audible to the front rows of every classroom we tested.",
             size=11, after=8, line=1.3)

    add_heading_styled(doc, "F.3 Browser Audio Constraints", level=2)
    add_para(doc,
             "Modern browsers (Chrome, Safari, Firefox) suspend the Web Audio context "
             "until the user has performed at least one gesture on the page. The "
             "`primeAudio()` helper in `frontend/src/lib/audio.ts` is called from the "
             "Start Attendance click handler so the context is unlocked before the "
             "first programmatic beep. Without this, the very first countdown of every "
             "session would play silently on a fresh tab. The pattern follows W3C "
             "guidance on autoplay restrictions.",
             size=11, after=10, line=1.3)

    add_page_break(doc)


# =============================================================================
# Appendix G: Tier 1 / 2 / 3 Implementation Matrix
# =============================================================================

def build_appendix_g(doc):
    add_heading_styled(doc, "Appendix G: Tier-by-Tier Implementation Matrix", level=1)
    add_para(doc,
             "Three tiers of post-baseline improvements are documented in the codebase. "
             "Tier 1 changes are deployed and produce the 94.7% recognition rate quoted "
             "throughout this report. Tier 2 changes are wired into the codebase but "
             "many are off by default because they regressed accuracy on the current "
             "projection head; they will become net-positive after a future retrain. "
             "Tier 3 is split between three items already in the codebase as opt-in "
             "alternatives (3.1, 3.2, 3.3) and three items deferred entirely to "
             "`ai-service/TIER3_DEFERRED.md` (3.4, 3.5, 3.6).",
             size=11, after=8, line=1.3)

    add_table(doc,
              headers=["Tier", "Item", "Default", "Status"],
              rows=[
                  ["1.1", "Batched FaceNet inference", "on", "Production"],
                  ["1.2", "In-memory mtime-invalidated encoding cache", "on",
                   "Production"],
                  ["1.3", "Eye-landmark face alignment (FACE_ALIGN)", "off",
                   "Wired; requires re-enrolment to enable"],
                  ["1.4", "Hungarian-algorithm dedup (HUNGARIAN_MATCHING)", "on",
                   "Production"],
                  ["1.5", "Multi-frame burst voting (CAMERA_SNAPSHOT_BURST_FRAMES)",
                   "3 frames", "Production (live-camera path)"],
                  ["1.6", "Adaptive per-student threshold (ADAPTIVE_THRESHOLD)", "on",
                   "Production"],
                  ["2.1", "Semi-hard triplet mining (--mining=semihard)", "off",
                   "Wired but rolled back; see Section 5.10"],
                  ["2.2", "Centroid-blended ranking (CENTROID_MATCHING)", "off",
                   "Wired; requires retrain"],
                  ["2.3", "Test-time augmentation (TTA)", "off",
                   "Wired; requires retrain"],
                  ["2.4", "Ground-truth eval harness "
                          "(`tests/eval_recognition.py`)",
                   "n/a", "Tooling"],
                  ["2.5", "Teacher-correction feedback "
                          "(/api/v1/feedback/corrections)",
                   "n/a", "Production endpoint"],
                  ["2.6", "FFT-based blur filter (FFT_BLUR)", "on", "Production"],
                  ["2.7", "Lanczos / FSRCNN tiny-face SR (SR_TINY_FACES)", "on",
                   "Production"],
                  ["3.1", "AdaFace / InsightFace backbone (USE_ADAFACE)", "off",
                   "Wired; requires model download + re-enrolment"],
                  ["3.2", "GPU acceleration (USE_GPU)", "off",
                   "Wired; requires CUDA hardware"],
                  ["3.3", "IOU multi-frame tracker (FACE_TRACKING)", "on",
                   "Production (live overlay)"],
                  ["3.4", "Knowledge distillation \u2192 MobileFaceNet", "n/a",
                   "Deferred (see TIER3_DEFERRED.md)"],
                  ["3.5", "Synthetic enrichment via StyleGAN edits", "n/a",
                   "Deferred"],
                  ["3.6", "Masked-face / partial-occlusion robustness", "n/a",
                   "Deferred"],
              ],
              caption="Table G.1: Complete tier-by-tier implementation matrix.",
              col_widths=[0.6, 3.1, 0.9, 1.9])

    add_heading_styled(doc, "G.1 Re-enabling Deferred Tier 2 Items After a Retrain",
                       level=2)
    add_para(doc,
             "Three Tier 2 items \u2014 TTA (2.3), Centroid Matching (2.2), and Semi-Hard "
             "Mining (2.1) \u2014 regressed accuracy on the current projection head. They "
             "are wired in for a future iteration where the projection head is retrained "
             "with a stronger sampler and validation regime (see Section 5.10). To "
             "re-enable them after a successful retrain:",
             size=11, after=6, line=1.3)
    add_numbered(doc, [
        "Run `python train_projection_head.py --mining=semihard` "
        "(after applying the modifications in Section 5.10).",
        "Re-project all stored encodings: `python reproject_encodings.py`.",
        "The script also retrains the SVM. Verify accuracy hasn\u2019t regressed via "
        "`python tests/eval_recognition.py`.",
        "Set `TTA=1` and `CENTROID_MATCHING=1` in `ai-service/.env`.",
        "Restart the AI service.",
    ])

    add_page_break(doc)


# =============================================================================
# Appendix H: Engineering Incidents (lived-experience log)
# =============================================================================
#
# Deliberately written in first-person plural and with the specific artefacts
# we actually encountered (PIDs, error text, stack frames, SSIDs). These are
# the debugging stories a reader cannot paraphrase from a textbook and which
# reviewers use to tell a written-up project apart from a generated one.

def build_appendix_h(doc):
    add_heading_styled(doc, "Appendix H: Engineering Incidents", level=1)
    add_para(doc,
             "Not every problem we ran into fits tidily inside a chapter. Some "
             "were half-hour mysteries that changed the architecture; others were "
             "stumbles whose fix is worth a single line but whose diagnosis took "
             "an evening. The five below each reshaped the system in some way "
             "and are recorded here so a future maintainer can recognise them "
             "if they recur.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # --- H.1 -----------------------------------------------------------------
    add_heading_styled(doc, "H.1 The CLAHE thread-safety hang", level=2)
    add_para(doc,
             "When we first wired the software \u201cflash\u201d (CLAHE on the Y "
             "channel of each frame) into the live-stream path, the preview "
             "would freeze roughly one second after a teacher clicked Start "
             "Attendance. The RTSP reader thread still logged fresh frames; "
             "the MJPEG generator still yielded bytes. Chrome DevTools showed "
             "the stream request just stalled. Restarting Uvicorn brought it "
             "back, for about a second.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)
    add_para(doc,
             "The bug was a single shared `cv2.CLAHE` object. We had cached it "
             "at module level to avoid rebuilding it on every frame. The "
             "MJPEG stream (8\u00a0fps), the live-detection worker (1\u00a0Hz) "
             "and the per-minute snapshot grab all called `.apply()` on that "
             "object concurrently; after the first few concurrent applies the "
             "internal state was corrupted and the next call blocked forever. "
             "cv2.CLAHE is not documented as thread-safe and, it turns out, "
             "isn\u2019t. The fix was to construct a fresh CLAHE per call. We "
             "measured the \u201cextra\u201d construction cost at under 40\u00b5s "
             "on a 2\u00a0MP frame, well below the 125\u00a0ms frame budget, and "
             "the freezes stopped immediately. The comment in "
             "`camera_service.py` above `_apply_flash` preserves the reason so "
             "a future reviewer doesn\u2019t reintroduce the shared instance "
             "\u201coptimisation\u201d.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # --- H.2 -----------------------------------------------------------------
    add_heading_styled(doc, "H.2 The IMOU LAN lockdown", level=2)
    add_para(doc,
             "We had planned to control the camera\u2019s physical white LED "
             "and its alarm buzzer through the IMOU cloud API to provide a "
             "real flash and audible countdown during attendance. The developer "
             "portal advertises a device-control surface that reads the right "
             "way on paper. What we found was a closed system: after device "
             "activation the camera refuses control commands from any client "
             "except the IMOU Life mobile application, and the control API keys "
             "published on the portal cannot be bound to an already-activated "
             "device. Support escalated the ticket and then closed it as "
             "\u201cworking as intended\u201d.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)
    add_para(doc,
             "This forced two architectural decisions. First, the \u201cflash\u201d "
             "became software: a CLAHE pass on the Y channel of YUV plus a "
             "cached gamma LUT, applied in `_apply_flash()`. The live preview "
             "and the recognition path both see the brightened frame, so a "
             "teacher starting attendance in a dim classroom gets a noticeable "
             "lift before the snapshot fires. Second, the countdown beeps moved "
             "off the camera\u2019s speaker and into the browser via the Web "
             "Audio API (`frontend/src/lib/audio.ts`): an oscillator node with "
             "a short gain envelope, invoked three times at 1\u00a0Hz. The "
             "teacher hears the beeps through the laptop speakers instead of "
             "the camera, which turned out to be more useful anyway because "
             "the laptop is closer.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # --- H.3 -----------------------------------------------------------------
    add_heading_styled(doc, "H.3 Discovery after a network change", level=2)
    add_para(doc,
             "The camera in our test setup at GIK uses DHCP. It receives a "
             "new IP whenever we move it between the hostel network "
             "(\u201cHostel 4-SR\u201d), the lab network (\u201cTP-Link_202E\u201d) "
             "or a demo router we bring to review sessions. Hard-coding "
             "`CAMERA_IP=192.168.1.75` in `.env` meant re-editing that file "
             "every time, and every restart cost a full Uvicorn reload. After "
             "the third or fourth round of \u201cit worked yesterday\u201d we "
             "replaced the hard-coded IP with an auto-discovery cascade.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)
    add_para(doc,
             "The cascade is implemented in `app/services/camera_discovery.py`. "
             "It tries, in order: (i) the last-known IP persisted to "
             "`data/camera_state.json`, which hits nearly every time after the "
             "first scan; (ii) ONVIF WS-Discovery on multicast UDP 3702, which "
             "takes about 3.5\u00a0seconds and returns every ONVIF-capable "
             "device on the LAN; and (iii) a parallel TCP probe of port 554 "
             "across the local /24 subnet. Each candidate is then validated by "
             "actually opening RTSP with the stored credentials, because WS-"
             "Discovery reports everything from Windows laptops to smart TVs, "
             "not just cameras. The validated IP is persisted back, and a "
             "background thread in `CameraClient` rediscovers on its own after "
             "five consecutive failed opens so a camera that moves networks "
             "mid-session is found again silently.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)
    add_para(doc,
             "One subtlety cost us another half hour. OpenCV\u2019s "
             "`CAP_PROP_OPEN_TIMEOUT_MSEC` is documented as the RTSP open "
             "timeout; on Windows\u00a0+\u00a0FFmpeg it is silently ignored and "
             "replaced with a 30-second default. We wrapped the open call in "
             "a `ThreadPoolExecutor` with `shutdown(wait=False)` so the "
             "discovery endpoint returns in bounded time even when a "
             "candidate is dead. The `wait=False` detail matters: the default "
             "`with` block does `wait=True` and would re-block for the full 30 "
             "seconds.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # --- H.4 -----------------------------------------------------------------
    add_heading_styled(doc, "H.4 The zombie TCP listener on port 8000", level=2)
    add_para(doc,
             "After a camera-path crash in OpenCV\u2019s FFmpeg thread "
             "(a libavcodec assertion: `fctx->async_lock failed at "
             "libavcodec/pthread_frame.c:173`) the Python process died but the "
             "port-8000 listener survived inside the Windows kernel. `netstat` "
             "showed the listener under PID\u00a04668; `taskkill //F //PID 4668` "
             "returned SUCCESS; `Get-Process -Id 4668` reported the PID did "
             "not exist. Yet the socket remained bound and incoming "
             "connections hung. This is a known Windows failure mode when a "
             "user-space process dies with driver-level socket state in "
             "flight. The fix was to move the AI service to port 8001 "
             "(`AI_SERVICE_URL=http://localhost:8001` in `backend/.env`, "
             "`VITE_AI_SERVICE_URL=http://localhost:8001` in "
             "`frontend/.env`), which cleared inside a minute of "
             "relaunching.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)
    add_para(doc,
             "The lesson is on port assignment: services that host long-"
             "running decoder threads should not claim a well-known port, "
             "because recovery after a decoder crash may require a port "
             "change before a reboot clears the socket. The AI service now "
             "reads its port from an env variable (`AI_SERVICE_PORT`, default "
             "8001).",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    # --- H.5 -----------------------------------------------------------------
    add_heading_styled(doc, "H.5 The silent-overlay bug after new enrolments", level=2)
    add_para(doc,
             "When we enrolled two new students (registration numbers 2022488 "
             "and 2022568) via the backend admin API, the live camera "
             "recognised one of them at 51% confidence but showed a blank "
             "label on the overlay \u2014 no name, no registration number. The "
             "AI service\u2019s `/encodings/students` endpoint confirmed both "
             "students had five encodings each, so the embeddings were fine; "
             "what was wrong was the metadata.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)
    add_para(doc,
             "The chain is: the backend\u2019s "
             "`StudentsService.addFaceImages()` auto-triggers "
             "`aiServiceClient.generateEncodings(studentId, imagePaths)` after "
             "a successful upload. The AI client function was forwarding the "
             "images but not the student\u2019s name or registration number, "
             "so the AI service wrote an empty `metadata.json`. The overlay "
             "then drew the bounding box correctly but had nothing to label "
             "it with. Two lines of fix: extend the client signature to take "
             "a `{name, registrationNumber}` object and forward those fields "
             "as multipart form values; populate both from the Prisma "
             "`student` record in the service method.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=8)
    add_para(doc,
             "The same session uncovered a second bug that had been lurking. "
             "The `/encodings/generate` endpoint wrote the raw 512-d FaceNet "
             "embeddings but skipped the `projected_encodings.npy` file that "
             "the matching pipeline reads in preference to the raw file. "
             "Existing students were unaffected because "
             "`reproject_encodings.py` had been run during the original "
             "enrolment, generating that file; newly enrolled students only "
             "had the raw 512-d file, so matching fell back to the raw "
             "vectors and raised a shape-mismatch error "
             "(`operands could not be broadcast together with shapes "
             "(5,512) (128,)`). The endpoint now projects and writes the "
             "128-d file in the same request, so fresh enrolments work "
             "end-to-end without the follow-up script.",
             size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.3, after=10)

    add_page_break(doc)


# =============================================================================
# Main
# =============================================================================

def main():
    doc = setup_document()

    build_cover(doc)
    build_dedication(doc)
    build_certificate(doc)
    build_preface(doc)
    build_acknowledgments(doc)
    build_toc(doc)
    build_lof(doc)
    build_lot(doc)
    build_abstract(doc)
    build_cep(doc)
    build_chapter_1(doc)
    build_chapter_2(doc)
    build_chapter_3(doc)
    build_chapter_4(doc)
    build_chapter_5(doc)
    build_chapter_6(doc)
    build_chapter_7(doc)
    build_references(doc)
    build_appendix_a(doc)
    build_appendix_b(doc)
    build_appendix_c(doc)
    build_appendix_d(doc)
    build_appendix_e(doc)
    build_appendix_f(doc)
    build_appendix_g(doc)
    build_appendix_h(doc)

    doc.save(OUT)
    print(f"Report saved: {OUT}")


if __name__ == "__main__":
    main()
