# -*- coding: utf-8 -*-
"""Reusable UvA-branded deck builder for the MSc thesis defense.

Design language (the distinctive, non-generic motif):
  * UvA red (#BC0031) primary, charcoal + warm greys support.
  * Georgia serif headers + Calibri body (not the generic all-Calibri look).
  * A red "kicker" section tag with a short red tick above every title.
  * The Amsterdam triple-cross rendered as a small red "x" accent and bullet.
  * Dark UvA-red section dividers with a faint xxx watermark.
  * A thin footer rule with author / context / page number on every slide.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn

# ---- palette ----
RED      = RGBColor.from_string("BC0031")
RED_DARK = RGBColor.from_string("840022")
RED_50   = RGBColor.from_string("DE8098")
RED_15   = RGBColor.from_string("F5D9E0")
RED_08   = RGBColor.from_string("FAEBEF")
BLACK    = RGBColor.from_string("1B1918")
INK      = RGBColor.from_string("2B2A29")
SLATE    = RGBColor.from_string("5B6168")
GREY500  = RGBColor.from_string("A8A29F")
GREY400  = RGBColor.from_string("D7D6D4")
GREY300  = RGBColor.from_string("E6E5E3")
GREY200  = RGBColor.from_string("F5F5F3")
WHITE    = RGBColor.from_string("FFFFFF")

HEAD = "Georgia"
BODY = "Calibri"

EMU_IN = 914400
SW, SH = 13.333, 7.5  # 16:9 inches

import os
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
LOGO_WHITE = os.path.join(ASSETS, "uva_logo_white.png")
LOGO_RED = os.path.join(ASSETS, "uva_logo_red.png")


def _set_bg(slide, color):
    el = slide.background.element
    # use a solid fill
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def _no_autofit(tf):
    try:
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
    except Exception:
        pass


def add_text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             space_after=6, line_spacing=1.0, wrap=True):
    """runs: list of paragraphs; each paragraph is list of (text, dict) run specs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    _no_autofit(tf)
    tf.vertical_anchor = anchor
    for m in (tf.margin_left, ):
        pass
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    first = True
    for para in runs:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        try:
            p.line_spacing = line_spacing
        except Exception:
            pass
        for text, spec in para:
            r = p.add_run(); r.text = text
            f = r.font
            f.name = spec.get("font", BODY)
            f.size = Pt(spec.get("size", 16))
            f.bold = spec.get("bold", False)
            f.italic = spec.get("italic", False)
            col = spec.get("color", INK)
            if isinstance(col, str):
                col = RGBColor.from_string(col)
            f.color.rgb = col
            if spec.get("spacing"):  # letter spacing in pt
                _letter_spacing(r, spec["spacing"])
    return tb


def _letter_spacing(run, pts):
    rPr = run._r.get_or_add_rPr()
    rPr.set("spc", str(int(pts * 100)))


def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=1.0, shape=MSO_SHAPE.RECTANGLE):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line; sp.line.width = Pt(line_w)
    return sp


def add_line(slide, x, y, w, color=GREY400, weight=1.0):
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Pt(weight))
    sp.shadow.inherit = False
    sp.fill.solid(); sp.fill.fore_color.rgb = color
    sp.line.fill.background()
    return sp


def add_image(slide, path, x, y, w=None, h=None):
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    return slide.shapes.add_picture(path, Inches(x), Inches(y), **kw)


class Deck:
    def __init__(self, footer="Vedarth Mittal  ·  MSc Thesis Defense  ·  University of Amsterdam"):
        self.prs = Presentation()
        self.prs.slide_width = Inches(SW)
        self.prs.slide_height = Inches(SH)
        self.footer = footer
        self.blank = self.prs.slide_layouts[6]
        self.n = 0

    def _slide(self):
        return self.prs.slides.add_slide(self.blank)

    # -------- chrome --------
    def _footer(self, slide, dark=False, number=True):
        col = GREY400 if dark else GREY500
        rule = RGBColor.from_string("6E3A47") if dark else GREY300
        add_line(slide, 0.7, SH - 0.52, SW - 1.4, color=rule, weight=1.0)
        add_text(slide, 0.7, SH - 0.46, 9.5, 0.3,
                 [[(self.footer, {"font": BODY, "size": 9.5, "color": col})]])
        if number:
            add_text(slide, SW - 1.7, SH - 0.46, 1.0, 0.3,
                     [[(f"{self.n:02d}", {"font": BODY, "size": 9.5, "color": col,
                                          "bold": True})]],
                     align=PP_ALIGN.RIGHT)

    def _kicker(self, slide, kicker, title, subtitle=None, title_size=30):
        # red tick + kicker tag
        add_rect(slide, 0.7, 0.62, 0.30, 0.085, fill=RED)
        add_text(slide, 1.06, 0.5, 9.0, 0.3,
                 [[(kicker.upper(), {"font": BODY, "size": 12.5, "bold": True,
                                     "color": RED, "spacing": 2.2})]])
        add_text(slide, 0.68, 0.86, SW - 1.5, 0.9,
                 [[(title, {"font": HEAD, "size": title_size, "bold": True, "color": INK})]],
                 line_spacing=1.0)
        if subtitle:
            add_text(slide, 0.7, 1.6, SW - 1.5, 0.5,
                     [[(subtitle, {"font": BODY, "size": 15, "italic": True,
                                   "color": SLATE})]])

    # -------- slide types --------
    def title_slide(self, title, subtitle, meta_lines, date_line):
        self.n += 1
        s = self._slide()
        _set_bg(s, RED)
        # faint xxx watermark (Amsterdam crosses), clear of the title block
        add_text(s, 9.5, 3.7, 4.0, 2.6,
                 [[("×××", {"font": HEAD, "size": 165, "bold": True,
                            "color": RED_DARK})]], align=PP_ALIGN.CENTER)
        # logo
        add_image(s, LOGO_WHITE, 0.78, 0.62, w=0.95)
        add_text(s, 1.85, 0.66, 8.0, 0.6,
                 [[("UNIVERSITY OF AMSTERDAM", {"font": BODY, "size": 12.5,
                    "bold": True, "color": WHITE, "spacing": 2.0})],
                  [("Faculty of Economics and Business", {"font": BODY, "size": 11,
                    "color": RED_15})]], space_after=2)
        # kicker
        add_text(s, 0.8, 2.05, 11.0, 0.4,
                 [[("MSc THESIS DEFENCE", {"font": BODY, "size": 13, "bold": True,
                    "color": RED_15, "spacing": 3.0})]])
        # title (sized to sit in two lines on the red field)
        add_text(s, 0.78, 2.52, 11.95, 1.9,
                 [[(title, {"font": HEAD, "size": 26, "bold": True, "color": WHITE})]],
                 line_spacing=1.08)
        add_text(s, 0.82, 4.32, 11.2, 0.8,
                 [[(subtitle, {"font": BODY, "size": 15, "italic": True, "color": RED_15})]],
                 line_spacing=1.08)
        # meta block
        add_line(s, 0.82, 5.3, 5.6, color=RED_50, weight=1.2)
        runs = [[(m, {"font": BODY, "size": 13.5, "color": WHITE})] for m in meta_lines]
        add_text(s, 0.82, 5.46, 8.0, 1.5, runs, space_after=3, line_spacing=1.05)
        add_text(s, 0.82, SH - 0.5, 8.0, 0.3,
                 [[(date_line, {"font": BODY, "size": 11.5, "color": RED_15})]])
        return s

    def section_slide(self, number, kicker, title, blurb=None):
        self.n += 1
        s = self._slide()
        _set_bg(s, BLACK)
        add_rect(s, 0, 0, 0.26, SH, fill=RED)
        add_text(s, 9.7, 2.0, 4.2, 3.2,
                 [[("×××", {"font": HEAD, "size": 150, "bold": True, "color": "2A2624"})]],
                 align=PP_ALIGN.CENTER)
        add_text(s, 0.95, 2.5, 3.0, 1.6,
                 [[(number, {"font": HEAD, "size": 96, "bold": True, "color": RED})]])
        add_text(s, 0.98, 2.2, 8.0, 0.4,
                 [[(kicker.upper(), {"font": BODY, "size": 13, "bold": True,
                    "color": RED_50, "spacing": 3.0})]])
        add_text(s, 2.7, 2.62, 9.6, 1.6,
                 [[(title, {"font": HEAD, "size": 38, "bold": True, "color": WHITE})]],
                 line_spacing=1.02)
        if blurb:
            add_text(s, 2.74, 4.05, 9.2, 1.2,
                     [[(blurb, {"font": BODY, "size": 15.5, "color": GREY400, "italic": True})]],
                     line_spacing=1.15)
        # manual footer (light on dark)
        add_text(s, 0.95, SH - 0.55, 9.0, 0.3,
                 [[(self.footer, {"font": BODY, "size": 9.5, "color": GREY500})]])
        add_text(s, SW - 1.7, SH - 0.55, 1.0, 0.3,
                 [[(f"{self.n:02d}", {"font": BODY, "size": 9.5, "color": GREY500,
                    "bold": True})]], align=PP_ALIGN.RIGHT)
        return s

    def content(self, kicker, title, subtitle=None, title_size=30):
        self.n += 1
        s = self._slide()
        _set_bg(s, WHITE)
        self._kicker(s, kicker, title, subtitle, title_size=title_size)
        self._footer(s)
        return s

    def closing_slide(self, title, lines, contact):
        self.n += 1
        s = self._slide()
        _set_bg(s, RED)
        add_image(s, LOGO_WHITE, 0.78, 0.62, w=0.95)
        add_text(s, 8.4, 3.0, 5.2, 3.2,
                 [[("×××", {"font": HEAD, "size": 200, "bold": True, "color": RED_DARK})]],
                 align=PP_ALIGN.CENTER)
        add_text(s, 0.8, 2.7, 11.0, 1.2,
                 [[(title, {"font": HEAD, "size": 44, "bold": True, "color": WHITE})]])
        add_line(s, 0.84, 3.95, 5.0, color=RED_50, weight=1.2)
        runs = [[(m, {"font": BODY, "size": 16, "color": WHITE})] for m in lines]
        add_text(s, 0.84, 4.15, 10.5, 1.6, runs, space_after=4, line_spacing=1.1)
        add_text(s, 0.84, SH - 0.7, 10.0, 0.4,
                 [[(contact, {"font": BODY, "size": 12.5, "color": RED_15})]])
        return s

    # -------- content widgets --------
    def bullets(self, slide, x, y, w, items, size=16, gap=10, lead_color=RED, h=4.0):
        """items: list of (text) or (text, level) or dict{'t','lvl','bold','color'}"""
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame; tf.word_wrap = True; _no_autofit(tf)
        tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
        first = True
        for it in items:
            if isinstance(it, dict):
                t = it.get("t", ""); lvl = it.get("lvl", 0)
                bold = it.get("bold", False); color = it.get("color", INK)
                sz = it.get("size", size)
            elif isinstance(it, tuple):
                t, lvl = it[0], it[1] if len(it) > 1 else 0
                bold = False; color = INK; sz = size
            else:
                t, lvl, bold, color, sz = it, 0, False, INK, size
            p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
            p.space_after = Pt(gap); p.space_before = Pt(0); p.line_spacing = 1.04
            if lvl == 0:
                marker = p.add_run(); marker.text = "▪  "
                marker.font.name = BODY; marker.font.size = Pt(sz - 1)
                marker.font.bold = True; marker.font.color.rgb = lead_color
            else:
                p.level = lvl
                marker = p.add_run(); marker.text = "·  "
                marker.font.name = BODY; marker.font.size = Pt(sz - 1)
                marker.font.color.rgb = GREY500
            r = p.add_run(); r.text = t
            r.font.name = BODY; r.font.size = Pt(sz if lvl == 0 else sz - 1)
            r.font.bold = bold; r.font.color.rgb = color
        return tb

    def stat(self, slide, x, y, w, value, label, value_color=RED, vsize=44, lsize=12.5,
             sub=None):
        add_text(slide, x, y, w, 0.8,
                 [[(value, {"font": HEAD, "size": vsize, "bold": True, "color": value_color})]],
                 align=PP_ALIGN.LEFT)
        add_text(slide, x, y + vsize/72.0 + 0.12, w, 0.6,
                 [[(label, {"font": BODY, "size": lsize, "color": SLATE})]]
                 + ([[(sub, {"font": BODY, "size": lsize - 1.5, "color": GREY500,
                             "italic": True})]] if sub else []),
                 align=PP_ALIGN.LEFT, space_after=1, line_spacing=1.0)

    def takeaway(self, slide, x, y, w, text, label="TAKEAWAY", h=0.95):
        add_rect(slide, x, y, w, h, fill=RED_08)
        add_rect(slide, x, y, 0.08, h, fill=RED)
        add_text(slide, x + 0.22, y + 0.13, max(w - 0.4, 3.6), 0.3,
                 [[(label, {"font": BODY, "size": 11, "bold": True, "color": RED,
                            "spacing": 1.8})]], wrap=False)
        add_text(slide, x + 0.22, y + 0.40, w - 0.45, h - 0.45,
                 [[(text, {"font": BODY, "size": 14.5, "color": INK})]],
                 line_spacing=1.06, anchor=MSO_ANCHOR.TOP)

    def card(self, slide, x, y, w, h, heading, body, head_color=RED, fill=GREY200):
        add_rect(slide, x, y, w, h, fill=fill)
        add_rect(slide, x, y, w, 0.07, fill=head_color)
        add_text(slide, x + 0.2, y + 0.18, w - 0.4, 0.4,
                 [[(heading, {"font": HEAD, "size": 15, "bold": True, "color": head_color})]])
        add_text(slide, x + 0.2, y + 0.62, w - 0.4, h - 0.7,
                 [[(body, {"font": BODY, "size": 12.5, "color": INK})]], line_spacing=1.05)

    def save(self, path):
        self.prs.save(path)
        return path
