"""Build the updated 13-slide HACKR B33 / Z3R0_6YT3 PowerPoint presentation."""
from __future__ import annotations

import json
import math
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT_PPTX = ROOT / "HACKR_B33_Updated.pptx"

# Color Palette
CREAM = RGBColor(0xFD, 0xF6, 0xE3)
SAND = RGBColor(0xF5, 0xE6, 0xC4)
DARK_BROWN = RGBColor(0x43, 0x28, 0x18)
MID_BROWN = RGBColor(0x6F, 0x45, 0x29)
ORANGE = RGBColor(0xD9, 0x6B, 0x27)
GOLD = RGBColor(0xF4, 0xA2, 0x1D)
SOFT_GOLD = RGBColor(0xF3, 0xDE, 0xAD)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_TAN = RGBColor(0xE6, 0xD2, 0xAA)
RED_ALERT = RGBColor(0xB9, 0x1C, 0x1C)
RED_BG = RGBColor(0xFE, 0xE2, 0xE2)
GREEN_OK = RGBColor(0x15, 0x80, 0x3D)
GREEN_BG = RGBColor(0xDC, 0xFC, 0xE7)
MUTED_TEXT = RGBColor(0x5C, 0x40, 0x33)

FONT_MAIN = "Calibri"
FONT_MONO = "Consolas"


def set_bg(slide, color: RGBColor = CREAM) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str = "",
    font_size: int = 12,
    bold: bool = False,
    color: RGBColor = DARK_BROWN,
    align=PP_ALIGN.LEFT,
    font_name: str = FONT_MAIN,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[str],
    font_size: int = 12,
    color: RGBColor = DARK_BROWN,
    space_after: int = 5,
    bullet_char: str = "• ",
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = f"{bullet_char}{item}"
        run.font.name = FONT_MAIN
        run.font.size = Pt(font_size)
        run.font.color.rgb = color
    return tb


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = WHITE,
    border_color: RGBColor | None = BORDER_TAN,
    border_pt: float = 1.0,
    rounded: bool = True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        shp.adjustments[0] = 0.04
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_hexagon(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    text: str = "",
    font_size: int = 11,
    text_color: RGBColor = WHITE,
    bold: bool = True,
    border_color: RGBColor | None = None,
    border_pt: float = 1.5,
):
    shp = slide.shapes.add_shape(MSO_SHAPE.HEXAGON, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if text:
        tf = shp.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.color.rgb = text_color
    return shp


def add_chrome(slide, title: str, slide_num: int, subtitle: str | None = None) -> None:
    set_bg(slide, CREAM)
    # Top-right decorative hexes
    add_hexagon(slide, 11.25, -0.35, 0.9, 0.8, GOLD)
    hx = slide.shapes.add_shape(MSO_SHAPE.HEXAGON, Inches(12.0), Inches(-0.55), Inches(1.8), Inches(1.6))
    hx.fill.background()
    hx.line.color.rgb = ORANGE
    hx.line.width = Pt(2.0)

    # Title
    add_textbox(slide, 0.6, 0.35, 10.6, 0.65, title, font_size=28, bold=True, color=DARK_BROWN)
    if subtitle:
        add_textbox(slide, 0.6, 0.98, 11.5, 0.35, subtitle, font_size=12, bold=False, color=MID_BROWN)

    # Footer
    add_textbox(
        slide,
        0.6,
        7.05,
        9.5,
        0.3,
        "Z3R0_6YT3  |  HACKR B33  |  CODEFORT 2027  |  PS-4 Honeypot-to-Threat-Intel Pipeline",
        font_size=9,
        color=MID_BROWN,
    )
    add_textbox(slide, 12.1, 7.05, 0.65, 0.3, str(slide_num), font_size=9, color=MID_BROWN, align=PP_ALIGN.RIGHT)


def build_deck(metrics: dict) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: TITLE
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, CREAM)
    cover_img = ASSETS / "cover_honey_cyber.png"
    if cover_img.exists():
        s1.shapes.add_picture(str(cover_img), Inches(0.0), Inches(0.0), width=Inches(6.667), height=Inches(7.5))

    hx1 = s1.shapes.add_shape(MSO_SHAPE.HEXAGON, Inches(11.6), Inches(-0.5), Inches(2.1), Inches(1.8))
    hx1.fill.background()
    hx1.line.color.rgb = ORANGE
    hx1.line.width = Pt(2.2)

    add_textbox(s1, 7.35, 0.65, 5.4, 0.35, "TEAM Z3R0_6YT3   ·   CODEFORT 2027", font_size=12, bold=True, color=ORANGE)
    add_textbox(
        s1,
        7.35,
        1.15,
        5.4,
        0.65,
        "Track: AI/ML for Security\nApply learning models to detection, triage and classification.",
        font_size=12,
        color=DARK_BROWN,
    )
    add_textbox(
        s1,
        7.35,
        1.95,
        5.5,
        0.8,
        "PS-4 · THREAT INTELLIGENCE & AI\nHoneypot-to-Threat-Intel Pipeline Using Hybrid ML/LLM Architecture",
        font_size=12,
        bold=True,
        color=MID_BROWN,
    )
    add_textbox(s1, 7.35, 2.95, 5.5, 2.1, "HACKR\nB33", font_size=60, bold=True, color=DARK_BROWN)
    add_textbox(
        s1,
        7.35,
        5.35,
        5.2,
        1.6,
        "Ankita  ·  Anuvab Roy  ·  Bhavesh Tickoo\nHarshit Jain  ·  Muralika Sajeev",
        font_size=13,
        color=DARK_BROWN,
    )

    # ------------------------------------------------------------------
    # SLIDE 2: INTRODUCTION
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "Introduction", 2)

    add_textbox(s2, 0.6, 1.45, 6.2, 0.35, "The context", font_size=16, bold=True, color=ORANGE)
    add_textbox(
        s2,
        0.6,
        1.85,
        6.2,
        0.9,
        "Honeypots are decoy systems that attract attackers and record connection attempts, targeted services, commands and payloads.",
        font_size=14,
        color=DARK_BROWN,
    )

    add_textbox(s2, 0.6, 3.05, 6.2, 0.35, "What we build", font_size=16, bold=True, color=ORANGE)
    add_textbox(
        s2,
        0.6,
        3.45,
        6.2,
        0.95,
        "A hybrid ML + LLM pipeline that turns anonymised honeypot observations into standardised, evidence-verified threat intelligence.",
        font_size=14,
        color=DARK_BROWN,
    )

    add_card(s2, 0.6, 4.95, 6.5, 1.55, fill_color=DARK_BROWN, border_color=None)
    add_textbox(s2, 0.85, 5.12, 6.0, 0.3, "CORE OBJECTIVE", font_size=11, bold=True, color=GOLD)
    add_textbox(
        s2,
        0.85,
        5.48,
        6.0,
        0.85,
        "Structured intelligence that is useful to analysts, traceable to observed evidence and safe to share.",
        font_size=14,
        color=WHITE,
    )

    # Updated 4-hexagon cluster (adds ML CLASSIFY)
    add_hexagon(s2, 7.85, 1.55, 2.35, 2.05, ORANGE, "OBSERVE\nhoneypot logs", font_size=13, text_color=WHITE)
    add_hexagon(s2, 9.75, 2.65, 2.35, 2.05, MID_BROWN, "CLASSIFY\nML behaviour", font_size=13, text_color=WHITE)
    add_hexagon(s2, 7.85, 3.75, 2.35, 2.05, DARK_BROWN, "EXPLAIN\nLLM narrative", font_size=13, text_color=WHITE)
    add_hexagon(s2, 9.75, 4.85, 2.35, 2.05, GOLD, "VERIFY\nevery claim", font_size=13, text_color=DARK_BROWN)

    # ------------------------------------------------------------------
    # SLIDE 3: THE PROBLEM
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, "The Problem", 3)

    problems = [
        ("1", "Slow to scale", "Manual inspection of large log volumes cannot keep pace with automated attacks."),
        ("2", "Noisy raw logs", "Events are duplicated, inconsistent or incomplete, making triage slow."),
        ("3", "Hard & unsafe to share", "Raw logs expose IPs and credentials—unsafe for hosted LLMs or external sharing."),
        ("4", "ML lacks context", "A bare class label gives analysts no readable narrative or command timeline."),
        ("5", "LLMs hallucinate", "Summaries may invent outcomes (e.g. 'installed') that logs never support."),
    ]
    card_w = 2.28
    gap = 0.22
    start_x = 0.6
    for idx, (num, head, body) in enumerate(problems):
        x = start_x + idx * (card_w + gap)
        add_card(s3, x, 1.55, card_w, 3.95, fill_color=WHITE, border_color=BORDER_TAN)
        add_hexagon(s3, x + 0.22, 1.8, 0.72, 0.62, ORANGE, num, font_size=14)
        add_textbox(s3, x + 0.2, 2.65, card_w - 0.4, 0.45, head, font_size=14, bold=True, color=DARK_BROWN)
        add_textbox(s3, x + 0.2, 3.2, card_w - 0.4, 2.0, body, font_size=12, color=MUTED_TEXT)

    add_card(s3, 0.6, 5.85, 12.13, 0.9, fill_color=DARK_BROWN, border_color=None)
    add_textbox(
        s3,
        0.85,
        6.08,
        11.6,
        0.45,
        "The gap: no pipeline that is privacy-safe, automated, explainable and evidence-checked.",
        font_size=16,
        bold=True,
        color=GOLD,
    )

    # ------------------------------------------------------------------
    # SLIDE 4: OUR SOLUTION AT A GLANCE
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "Our Solution at a Glance", 4)

    stages = [
        ("01", "HONEYPOT", ORANGE, WHITE, "Cowrie decoy records attacker activity"),
        ("02", "ANONYMISE", ORANGE, WHITE, "Mask IPs & creds; fail-closed gate"),
        ("03", "ML CLASSIFY", GOLD, DARK_BROWN, "Calibrated RF labels (+ LogReg baseline)"),
        ("04", "LLM ANALYSE", GOLD, DARK_BROWN, "Pretrained LLM writes claims + event IDs"),
        ("05", "VERIFY", DARK_BROWN, WHITE, "Six checks reject unsupported claims"),
        ("06", "STIX 2.1", ORANGE, WHITE, "Standard, shareable threat intel"),
        ("07", "DASHBOARD", ORANGE, WHITE, "Analyst views, evidence, confidence"),
    ]
    hx_w = 1.6
    hx_gap = 0.14
    sx = 0.65
    for idx, (num, title, col, tcol, desc) in enumerate(stages):
        x = sx + idx * (hx_w + hx_gap)
        add_textbox(s4, x, 1.45, hx_w, 0.3, num, font_size=11, bold=True, color=MID_BROWN, align=PP_ALIGN.CENTER)
        add_hexagon(s4, x, 1.82, hx_w, 1.45, col, title, font_size=11, text_color=tcol)
        add_textbox(s4, x - 0.04, 3.4, hx_w + 0.08, 0.85, desc, font_size=11, color=DARK_BROWN, align=PP_ALIGN.CENTER)

    pillars = [
        ("Privacy first", "Only anonymised data ever reaches an LLM; the egress gate fails closed."),
        ("Evidence first", "Every claim must cite existing log events before becoming intelligence."),
        ("Measured", "ML and LLM are evaluated separately, then compared in a 3-way ablation."),
    ]
    pw = 3.85
    pgap = 0.29
    for idx, (pt, pb) in enumerate(pillars):
        x = 0.6 + idx * (pw + pgap)
        add_card(s4, x, 4.7, pw, 1.9, fill_color=WHITE, border_color=BORDER_TAN)
        add_textbox(s4, x + 0.25, 4.95, pw - 0.5, 0.38, pt, font_size=15, bold=True, color=ORANGE)
        add_textbox(s4, x + 0.25, 5.42, pw - 0.5, 0.95, pb, font_size=12.5, color=DARK_BROWN)

    # ------------------------------------------------------------------
    # SLIDE 5: SYSTEM ARCHITECTURE (SIMPLIFIED 3-TIER VIEW)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_chrome(
        s5,
        "System Architecture",
        5,
        subtitle="Three-stage modular pipeline: fail-closed privacy before AI, deterministic verification after AI.",
    )

    tiers = [
        (
            "1. INGEST & PRIVACY",
            ORANGE,
            1.45,
            [
                ("Cowrie Honeypot", "SSH/Telnet decoy\nJSON event stream", WHITE, ORANGE),
                ("Ingest & Sessionize", "FastAPI + Pandas\nGroup by session ID", WHITE, ORANGE),
                ("Anonymization Engine", "Keyed HMAC-SHA256\n+ Regex redaction", SAND, ORANGE),
                ("Privacy Egress Gate", "Pydantic fail-closed\nBlocks raw PII/IPs", RED_BG, RED_ALERT),
            ],
        ),
        (
            "2. HYBRID AI & VERIFICATION",
            DARK_BROWN,
            3.25,
            [
                ("Feature Extraction", "13 session features\n(counts, ratios, timing)", WHITE, GOLD),
                ("ML Classifier", "Calibrated RF + LogReg\nLabel + confidence", WHITE, GOLD),
                ("LLM Analysis Engine", "Hosted API / Ollama\nClaims + event IDs", WHITE, GOLD),
                ("Evidence Verifier", "V1–V6 deterministic\nRejects hallucinations", DARK_BROWN, DARK_BROWN),
            ],
        ),
        (
            "3. INTEL & ANALYST UI",
            MID_BROWN,
            5.05,
            [
                ("Evidence Store", "Unaltered raw Cowrie\nevents (local only)", SAND, MID_BROWN),
                ("STIX 2.1 Generator", "Python stix2 bundle\n+ schema validation", GREEN_BG, GREEN_OK),
                ("SQLite + FastAPI", "Stores sessions, ML,\nclaims & STIX bundles", WHITE, ORANGE),
                ("Streamlit Dashboard", "Overview · Explorer ·\nReport · Eval + Export", DARK_BROWN, DARK_BROWN),
            ],
        ),
    ]

    for tier_title, tier_col, ty, boxes in tiers:
        add_card(s5, 0.6, ty, 12.13, 1.55, fill_color=WHITE, border_color=BORDER_TAN)
        add_textbox(s5, 0.78, ty + 0.08, 4.0, 0.28, tier_title, font_size=10.5, bold=True, color=tier_col)
        bw = 2.65
        bgap = 0.33
        bx0 = 0.82
        for j, (btitle, bsub, bfill, bborder) in enumerate(boxes):
            bx = bx0 + j * (bw + bgap)
            by = ty + 0.40
            bh = 1.0
            add_card(s5, bx, by, bw, bh, fill_color=bfill, border_color=bborder, border_pt=1.5)
            tcol = WHITE if bfill == DARK_BROWN else DARK_BROWN
            scol = SOFT_GOLD if bfill == DARK_BROWN else MUTED_TEXT
            add_textbox(s5, bx + 0.1, by + 0.08, bw - 0.2, 0.32, btitle, font_size=12, bold=True, color=tcol, align=PP_ALIGN.CENTER)
            add_textbox(s5, bx + 0.1, by + 0.42, bw - 0.2, 0.52, bsub, font_size=10, color=scol, align=PP_ALIGN.CENTER)
            if j < len(boxes) - 1:
                add_textbox(s5, bx + bw + 0.02, by + 0.30, 0.28, 0.35, "→", font_size=16, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)

    # ------------------------------------------------------------------
    # SLIDE 6: PRIVACY FIRST
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "Privacy First: Anonymise & Gate", 6)

    add_card(s6, 0.6, 1.45, 5.2, 2.35, fill_color=WHITE, border_color=BORDER_TAN)
    add_textbox(s6, 0.85, 1.65, 4.7, 0.3, "RAW LOG", font_size=11, bold=True, color=ORANGE)
    add_textbox(
        s6,
        0.85,
        2.1,
        4.7,
        1.4,
        'src_ip:   "203.0.113.10"\nusername: "root"\npassword: "admin123"',
        font_size=15,
        color=DARK_BROWN,
        font_name=FONT_MONO,
    )

    add_textbox(s6, 6.0, 2.3, 1.3, 0.6, "➜", font_size=36, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)

    add_card(s6, 7.53, 1.45, 5.2, 2.35, fill_color=DARK_BROWN, border_color=None)
    add_textbox(s6, 7.78, 1.65, 4.7, 0.3, "ANONYMISED", font_size=11, bold=True, color=GOLD)
    add_textbox(
        s6,
        7.78,
        2.1,
        4.7,
        1.4,
        'src_pseudonym: "ip_9f3a1c"\nusername:      "REDACTED"\npassword:      "REDACTED"',
        font_size=15,
        color=WHITE,
        font_name=FONT_MONO,
    )

    priv_cards = [
        ("1", "Pseudonymise", "Keyed HMAC-SHA256 swaps IPs for stable pseudonyms—sessions stay linkable without exposing IPs."),
        ("2", "Redact", "Regex rules strip credentials, emails and internal hostnames before any ML or LLM step."),
        ("3", "Egress gate", "Scans every outgoing payload and blocks raw identifiers. Fails closed: if check fails, nothing leaves."),
    ]
    cw = 3.85
    cgap = 0.29
    for idx, (num, head, body) in enumerate(priv_cards):
        x = 0.6 + idx * (cw + cgap)
        add_card(s6, x, 4.25, cw, 2.45, fill_color=WHITE, border_color=BORDER_TAN)
        add_hexagon(s6, x + 0.25, 4.5, 0.65, 0.58, ORANGE, num, font_size=13)
        add_textbox(s6, x + 1.05, 4.58, 2.5, 0.4, head, font_size=15, bold=True, color=DARK_BROWN)
        add_textbox(s6, x + 0.25, 5.28, cw - 0.5, 1.2, body, font_size=12.5, color=MUTED_TEXT)

    # ------------------------------------------------------------------
    # SLIDE 7: ML CLASSIFICATION (ENRICHED FOR MEMBER 2)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_chrome(
        s7,
        "ML Classification (Session Behaviour)",
        7,
        subtitle="13 engineered session features · 1,500 synthetic Cowrie sessions (80/20 stratified split, CPU-only).",
    )

    # Table (left)
    rows_data = [
        ("Observed behaviour", "ML class"),
        ("8–65 failed logins, high event rate", "Brute force"),
        ("whoami, uname, id, /etc/passwd", "Post-auth discovery"),
        ("wget, curl, tftp + URL indicator", "Download attempt"),
        ("Cron, authorized_keys, systemctl", "Persistence attempt"),
        ("Routine checks / brief failed probe", "Benign / inconclusive"),
    ]
    tbl_shape = s7.shapes.add_table(len(rows_data), 2, Inches(0.6), Inches(1.45), Inches(6.6), Inches(3.25))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(3.9)
    tbl.columns[1].width = Inches(2.7)
    for r_idx, (c0, c1) in enumerate(rows_data):
        for c_idx, val in enumerate((c0, c1)):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = DARK_BROWN
            elif r_idx % 2 == 1:
                cell.fill.fore_color.rgb = WHITE
            else:
                cell.fill.fore_color.rgb = SOFT_GOLD
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = val
            run.font.name = FONT_MAIN
            run.font.size = Pt(12)
            run.font.bold = (r_idx == 0 or c_idx == 1)
            run.font.color.rgb = WHITE if r_idx == 0 else DARK_BROWN

    # Engineered Features Card (bottom left)
    add_card(s7, 0.6, 4.9, 6.6, 1.85, fill_color=WHITE, border_color=BORDER_TAN)
    add_textbox(s7, 0.8, 5.02, 6.2, 0.3, "Models & Engineered Session Features (13 total)", font_size=13, bold=True, color=ORANGE)
    add_bullets(
        s7,
        0.8,
        5.36,
        6.2,
        1.3,
        [
            "Primary: Calibrated Random Forest (sigmoid CV=5) | Baseline: Logistic Regression",
            "Auth & Timing: failed_logins, login_success, duration_s, events_per_second",
            "Commands: command_count, unique_ratio, recon/download/persistence token counts",
        ],
        font_size=11,
        color=DARK_BROWN,
        space_after=4,
    )

    # Right: Feature Importance chart
    add_card(s7, 7.45, 1.45, 5.28, 3.85, fill_color=WHITE, border_color=BORDER_TAN)
    fi_img = ASSETS / "feature_importance_rf.png"
    if fi_img.exists():
        s7.shapes.add_picture(str(fi_img), Inches(7.55), Inches(1.52), width=Inches(5.08))

    rf_m = metrics.get("random_forest_calibrated", {})
    add_card(s7, 7.45, 5.48, 5.28, 1.27, fill_color=DARK_BROWN, border_color=None)
    add_textbox(s7, 7.65, 5.58, 4.9, 0.28, "WHY CALIBRATED RANDOM FOREST?", font_size=10.5, bold=True, color=GOLD)
    add_textbox(
        s7,
        7.65,
        5.90,
        4.9,
        0.78,
        f"Captures non-linear command + timing interactions. Calibrated probabilities (Brier: {rf_m.get('brier_multiclass', 0.0006):.4f}) tell Verifier V6 when ML is confident.",
        font_size=11.5,
        color=WHITE,
    )

    # ------------------------------------------------------------------
    # SLIDE 8: LLM + EVIDENCE VERIFIER
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "LLM + Evidence Verifier", 8)

    pills = [
        ("ML: identifies the behaviour", WHITE, ORANGE),
        ("LLM: explains the behaviour", WHITE, ORANGE),
        ("Verifier: checks the explanation", DARK_BROWN, WHITE),
    ]
    for idx, (ptxt, pfill, ptcol) in enumerate(pills):
        px = 0.6 + idx * 2.85
        add_card(s8, px, 1.42, 2.68, 0.52, fill_color=pfill, border_color=GOLD if pfill == DARK_BROWN else BORDER_TAN, border_pt=1.4)
        add_textbox(s8, px + 0.08, 1.50, 2.52, 0.36, ptxt, font_size=11.5, bold=True, color=ptcol, align=PP_ALIGN.CENTER)

    checks = [
        ("V1 Schema", "Valid JSON with all required Pydantic fields"),
        ("V2 Evidence", "Cited event IDs actually exist in raw session"),
        ("V3 Entity grounding", "URLs, IPs, hashes & files appear in cited events"),
        ("V4 Recalculation", "Counts, durations and ordering are accurate"),
        ("V5 ATT&CK support", "Technique backed by observed commands"),
        ("V6 ML consistency", "LLM view does not conflict with ML label"),
    ]
    vw, vh = 2.55, 1.85
    for idx, (vhead, vbody) in enumerate(checks):
        r = idx // 3
        c = idx % 3
        vx = 0.6 + c * (vw + 0.2)
        vy = 2.15 + r * (vh + 0.2)
        add_card(s8, vx, vy, vw, vh, fill_color=WHITE, border_color=BORDER_TAN)
        add_textbox(s8, vx + 0.18, vy + 0.18, vw - 0.36, 0.35, vhead, font_size=13.5, bold=True, color=ORANGE)
        add_textbox(s8, vx + 0.18, vy + 0.65, vw - 0.36, 1.0, vbody, font_size=11.5, color=DARK_BROWN)

    # Prompt injection defence bar
    add_card(s8, 0.6, 6.18, 8.05, 0.58, fill_color=SAND, border_color=ORANGE, border_pt=1.0)
    add_textbox(
        s8,
        0.78,
        6.28,
        7.7,
        0.38,
        "Prompt-Injection Defence: Attacker commands are wrapped as untrusted data, never instructions.",
        font_size=11.5,
        bold=True,
        color=DARK_BROWN,
    )

    # Right Example Card
    add_card(s8, 8.85, 2.15, 3.88, 4.61, fill_color=WHITE, border_color=BORDER_TAN)
    add_textbox(s8, 9.1, 2.35, 3.4, 0.28, "EXAMPLE", font_size=10.5, bold=True, color=ORANGE)
    add_textbox(s8, 9.1, 2.7, 3.4, 0.45, "“Attacker installed ransomware.”", font_size=13, bold=True, color=DARK_BROWN)
    add_card(s8, 9.1, 3.22, 1.45, 0.38, fill_color=RED_ALERT, border_color=None)
    add_textbox(s8, 9.1, 3.27, 1.45, 0.28, "REJECTED", font_size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(
        s8,
        9.1,
        3.70,
        3.4,
        0.8,
        "Log shows only a wget command: an attempt, not a completed install.",
        font_size=11.5,
        color=MUTED_TEXT,
    )

    add_textbox(s8, 9.1, 4.75, 3.4, 0.45, "“Download command was entered.”", font_size=13, bold=True, color=DARK_BROWN)
    add_card(s8, 9.1, 5.27, 1.45, 0.38, fill_color=GREEN_OK, border_color=None)
    add_textbox(s8, 9.1, 5.32, 1.45, 0.28, "VERIFIED", font_size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s8, 9.1, 5.75, 3.4, 0.4, "Found in event_014.", font_size=11.5, color=MUTED_TEXT)

    # ------------------------------------------------------------------
    # SLIDE 9: STIX OUTPUT & ANALYST DASHBOARD
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "STIX Output & Analyst Dashboard", 9)

    add_textbox(s9, 0.6, 1.4, 5.8, 0.35, "STIX 2.1 intelligence", font_size=16, bold=True, color=ORANGE)
    stix_objs = [
        ("Identity", "Who generated the intel"),
        ("Observed Data", "What was observed"),
        ("Indicator", "A detection indicator"),
        ("Attack Pattern", "A supported technique"),
        ("Relationship", "How objects relate"),
        ("Report", "Analyst-readable summary"),
    ]
    for idx, (st_t, st_d) in enumerate(stix_objs):
        r = idx // 2
        c = idx % 2
        sx = 0.6 + c * 2.95
        sy = 1.9 + r * 1.18
        add_card(s9, sx, sy, 2.75, 1.0, fill_color=WHITE, border_color=BORDER_TAN)
        add_textbox(s9, sx + 0.18, sy + 0.14, 2.4, 0.3, st_t, font_size=13, bold=True, color=DARK_BROWN)
        add_textbox(s9, sx + 0.18, sy + 0.48, 2.4, 0.35, st_d, font_size=11.5, color=MUTED_TEXT)

    add_textbox(
        s9,
        0.6,
        5.55,
        5.8,
        0.65,
        "Validated with stix2 and a STIX validator. Pseudonymised IPs are never published as public indicators.",
        font_size=11.5,
        color=MUTED_TEXT,
    )

    add_textbox(s9, 6.85, 1.4, 5.8, 0.35, "Analyst dashboard (Streamlit · 4 views)", font_size=16, bold=True, color=ORANGE)
    dash_views = [
        ("1", "Overview", "Attack statistics and behaviour categories", ORANGE),
        ("2", "Session Explorer", "Events, commands and ML confidence", ORANGE),
        ("3", "Intelligence Report", "LLM summary with verified claims", DARK_BROWN),
        ("4", "Evaluation", "ML and LLM performance metrics", ORANGE),
    ]
    for idx, (dnum, dtitle, ddesc, dcol) in enumerate(dash_views):
        r = idx // 2
        c = idx % 2
        dx = 6.85 + c * 2.98
        dy = 1.9 + r * 1.75
        add_card(s9, dx, dy, 2.8, 1.55, fill_color=WHITE, border_color=BORDER_TAN)
        add_hexagon(s9, dx + 0.2, dy + 0.18, 0.62, 0.54, dcol, dnum, font_size=12)
        add_textbox(s9, dx + 0.2, dy + 0.82, 2.4, 0.32, dtitle, font_size=13, bold=True, color=DARK_BROWN)
        add_textbox(s9, dx + 0.2, dy + 1.14, 2.4, 0.35, ddesc, font_size=11, color=MUTED_TEXT)

    add_textbox(
        s9,
        6.85,
        5.55,
        5.8,
        0.4,
        "One-click STIX 2.1 bundle download directly from the dashboard.",
        font_size=11.5,
        bold=True,
        color=DARK_BROWN,
    )

    # ------------------------------------------------------------------
    # SLIDE 10: EVALUATION PLAN & INITIAL BENCHMARK
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_chrome(
        s10,
        "Evaluation Plan & Initial ML Benchmark",
        10,
        subtitle="ML benchmark measured on 1,500 synthetic sessions (test n=300); next: 40 manually annotated + live Cowrie sessions.",
    )

    # Left: Confusion matrix + measured numbers
    add_card(s10, 0.6, 1.45, 4.35, 5.3, fill_color=WHITE, border_color=BORDER_TAN)
    add_textbox(s10, 0.8, 1.60, 3.95, 0.35, "ML Evaluation (Measured)", font_size=14.5, bold=True, color=ORANGE)
    cm_img = ASSETS / "confusion_matrix_rf.png"
    if cm_img.exists():
        s10.shapes.add_picture(str(cm_img), Inches(0.75), Inches(1.98), width=Inches(4.05))

    lr_m = metrics.get("logistic_regression", {})
    add_textbox(
        s10,
        0.8,
        5.42,
        3.95,
        1.2,
        f"• RF (Calibrated): Acc {rf_m.get('accuracy', 0.9833):.2f} · F1 {rf_m.get('f1_macro', 0.9833):.2f} · Brier {rf_m.get('brier_multiclass', 0.0234):.4f}\n"
        f"• LogReg Baseline: Acc {lr_m.get('accuracy', 0.97):.2f} · F1 {lr_m.get('f1_macro', 0.9698):.2f} · Brier {lr_m.get('brier_multiclass', 0.0353):.4f}\n"
        f"• 5-fold CV Macro-F1: {rf_m.get('cv5_f1_macro_mean', 0.9892):.4f} ± {rf_m.get('cv5_f1_macro_std', 0.0068):.4f} (synthetic)",
        font_size=10.8,
        color=DARK_BROWN,
    )

    # Middle: LLM Evaluation & Targets
    add_card(s10, 5.15, 1.45, 3.85, 5.3, fill_color=WHITE, border_color=BORDER_TAN)
    add_textbox(s10, 5.35, 1.60, 3.45, 0.35, "LLM & Verifier Targets", font_size=14.5, bold=True, color=ORANGE)
    add_bullets(
        s10,
        5.35,
        2.10,
        3.45,
        4.4,
        [
            "JSON schema validity: 100% (V1)",
            "Evidence citation accuracy: 100% (V2)",
            "Unsupported-claim rate: 0% post-verifier",
            "IOC extraction precision & recall",
            "ATT&CK mapping accuracy vs. ground truth",
            "Prompt-injection robustness suite",
            "40 manually annotated sessions for real-world validation",
        ],
        font_size=12,
        color=DARK_BROWN,
        space_after=10,
    )

    # Right: 3-Way Ablation
    add_card(s10, 9.2, 1.45, 3.53, 5.3, fill_color=WHITE, border_color=BORDER_TAN)
    add_textbox(s10, 9.4, 1.60, 3.15, 0.35, "Does the verifier help?", font_size=14.5, bold=True, color=ORANGE)
    ablation = [
        ("1  Rules only", SOFT_GOLD, DARK_BROWN),
        ("2  LLM, no verification", SOFT_GOLD, DARK_BROWN),
        ("3  LLM + verification (Ours)", DARK_BROWN, WHITE),
    ]
    for idx, (atxt, afill, atcol) in enumerate(ablation):
        ay = 2.2 + idx * 1.05
        add_card(s10, 9.45, ay, 3.03, 0.82, fill_color=afill, border_color=None)
        add_textbox(s10, 9.6, ay + 0.22, 2.75, 0.38, atxt, font_size=12.5, bold=True, color=atcol)

    add_textbox(
        s10,
        9.45,
        5.45,
        3.03,
        0.9,
        "Same sessions, same metrics—proving V1–V6 eliminates unsupported claims.",
        font_size=11.5,
        color=MUTED_TEXT,
    )

    # ------------------------------------------------------------------
    # SLIDE 11: TECH STACK, FEASIBILITY & TEAM
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "Tech Stack, Feasibility & Team", 11)

    stack = [
        ("Purpose", "Technology"),
        ("Honeypot", "Cowrie, Docker"),
        ("Processing", "Python 3.11+, Pandas"),
        ("ML", "Scikit-learn, Joblib"),
        ("LLM", "Hosted API (Ollama fallback)"),
        ("Backend", "FastAPI, Pydantic, SQLite"),
        ("Intelligence", "stix2 (STIX 2.1)"),
        ("Dashboard", "Streamlit"),
        ("Delivery", "Docker, GitHub"),
    ]
    st_tbl = s11.shapes.add_table(len(stack), 2, Inches(0.6), Inches(1.45), Inches(6.25), Inches(4.65)).table
    st_tbl.columns[0].width = Inches(2.15)
    st_tbl.columns[1].width = Inches(4.1)
    for r_idx, (p0, p1) in enumerate(stack):
        for c_idx, val in enumerate((p0, p1)):
            cell = st_tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = DARK_BROWN if r_idx == 0 else (WHITE if r_idx % 2 == 1 else SOFT_GOLD)
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(12)
            r.font.bold = (r_idx == 0 or c_idx == 0)
            r.font.color.rgb = WHITE if r_idx == 0 else DARK_BROWN

    add_textbox(
        s11,
        0.6,
        6.25,
        6.25,
        0.5,
        "Runs on Windows (WSL2) & macOS. CPU-only (<1s/session inference), no GPU needed.",
        font_size=11.5,
        bold=True,
        color=MID_BROWN,
    )

    add_textbox(s11, 7.2, 1.42, 5.5, 0.35, "Five roles, parallel work", font_size=16, bold=True, color=ORANGE)
    roles = [
        ("1", "Research & security · Ankita", "ATT&CK rules, privacy policy, 40 annotated sessions"),
        ("2", "ML engineer · Harshit Jain", "Synthetic dataset, 13 features, RF/LogReg, eval"),
        ("3", "LLM & verification · Muralika Sajeev", "Prompts, claims JSON, injection tests"),
        ("4", "Backend & data · Anuvab Roy", "Anonymiser, egress gate, FastAPI, STIX export"),
        ("5", "Frontend & integration · Bhavesh Tickoo", "Streamlit dashboard, E2E tests, demo"),
    ]
    for idx, (rnum, rtitle, rdesc) in enumerate(roles):
        ry = 1.9 + idx * 0.96
        add_card(s11, 7.2, ry, 5.53, 0.82, fill_color=WHITE, border_color=BORDER_TAN)
        add_hexagon(s11, 7.38, ry + 0.14, 0.56, 0.50, ORANGE, rnum, font_size=12)
        add_textbox(s11, 8.08, ry + 0.10, 4.5, 0.3, rtitle, font_size=12.5, bold=True, color=DARK_BROWN)
        add_textbox(s11, 8.08, ry + 0.42, 4.5, 0.32, rdesc, font_size=11, color=MUTED_TEXT)

    # ------------------------------------------------------------------
    # SLIDE 12: IMPACT & NEXT STEPS
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, "Impact & Next Steps", 12)

    add_textbox(s12, 0.6, 1.42, 5.5, 0.35, "Relevance & impact", font_size=16, bold=True, color=ORANGE)
    impacts = [
        ("1", "Analyst-ready", "Structured, explainable records cut manual log triage."),
        ("2", "Trustworthy AI", "Every claim traces to a log event; unsupported ones are rejected."),
        ("3", "Shareable", "STIX 2.1 output and anonymisation make intel safe to exchange."),
    ]
    for idx, (inum, ititle, idesc) in enumerate(impacts):
        iy = 1.95 + idx * 1.55
        add_card(s12, 0.6, iy, 5.65, 1.32, fill_color=WHITE, border_color=BORDER_TAN)
        add_hexagon(s12, 0.82, iy + 0.34, 0.65, 0.58, ORANGE, inum, font_size=13)
        add_textbox(s12, 1.65, iy + 0.25, 4.4, 0.35, ititle, font_size=14.5, bold=True, color=DARK_BROWN)
        add_textbox(s12, 1.65, iy + 0.65, 4.4, 0.52, idesc, font_size=12, color=MUTED_TEXT)

    add_textbox(s12, 6.65, 1.42, 5.5, 0.35, "Roadmap", font_size=16, bold=True, color=ORANGE)
    roadmap = [
        ("Dec 2–5", "Prototype: synthetic logs, ML baseline, validated STIX", True),
        ("Dec 9–15", "Live Cowrie honeypot and real log collection", False),
        ("Dec 16–29", "Anonymisation, features and ML refinement", False),
        ("Dec 30–Jan 12", "LLM integration, V1–V6 verifier and STIX", False),
        ("Jan 13–Feb 4", "Dashboard, full integration, final polish", False),
    ]
    for idx, (dates, task, highlight) in enumerate(roadmap):
        ry = 1.95 + idx * 0.85
        add_card(s12, 6.65, ry, 6.08, 0.72, fill_color=DARK_BROWN if highlight else WHITE, border_color=None if highlight else BORDER_TAN)
        add_textbox(s12, 6.85, ry + 0.19, 1.6, 0.34, dates, font_size=12, bold=True, color=GOLD if highlight else ORANGE)
        add_textbox(s12, 8.5, ry + 0.19, 4.05, 0.34, task, font_size=12, color=WHITE if highlight else DARK_BROWN)

    add_textbox(
        s12,
        6.65,
        6.25,
        6.08,
        0.5,
        "Future: TAXII 2.1, MISP / OpenCTI, multi-honeypot, React + PostgreSQL. Dates are proposed, not organiser milestones.",
        font_size=10.5,
        color=MUTED_TEXT,
    )

    # ------------------------------------------------------------------
    # SLIDE 13: THANK YOU
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    set_bg(s13, CREAM)
    if cover_img.exists():
        s13.shapes.add_picture(str(cover_img), Inches(0.0), Inches(0.0), width=Inches(6.667), height=Inches(7.5))

    hx13 = s13.shapes.add_shape(MSO_SHAPE.HEXAGON, Inches(11.6), Inches(-0.5), Inches(2.1), Inches(1.8))
    hx13.fill.background()
    hx13.line.color.rgb = ORANGE
    hx13.line.width = Pt(2.2)

    add_textbox(s13, 7.35, 2.0, 5.4, 2.0, "THANK\nYOU!", font_size=58, bold=True, color=DARK_BROWN)
    add_textbox(
        s13,
        7.35,
        4.35,
        5.3,
        1.1,
        "Questions? We would love to show the live demo: one attacker, one investigation, one verified STIX bundle.",
        font_size=15,
        color=DARK_BROWN,
    )
    add_textbox(
        s13,
        7.35,
        6.2,
        5.3,
        0.35,
        "Z3R0_6YT3  |  HACKR B33  |  CODEFORT 2027  |  PS-4",
        font_size=11,
        bold=True,
        color=MID_BROWN,
    )

    prs.save(OUT_PPTX)
    print(f"Saved {OUT_PPTX}")


def main() -> None:
    metrics_file = ROOT / "ml" / "metrics_summary.json"
    metrics = json.loads(metrics_file.read_text(encoding="utf-8")) if metrics_file.exists() else {}
    build_deck(metrics)


if __name__ == "__main__":
    main()
