# -*- coding: utf-8 -*-
"""Build the reusable UvA thesis-presentation TEMPLATE deck."""
import os
from uva_deck import (Deck, add_text, add_image, add_rect, PP_ALIGN,
                      RED, RED_DARK, INK, SLATE, GREY200, WHITE, ASSETS)

HERE = os.path.dirname(os.path.abspath(__file__))

d = Deck()

# 1. Title layout
d.title_slide(
    title="Thesis Title Goes Here:\nClear, Specific, Two Lines Maximum",
    subtitle="A short, plain-language subtitle that frames the contribution",
    meta_lines=[
        "Author Name  ·  Student number 00000000",
        "Supervisor: Prof. dr. Supervisor Name",
        "Second reader: Second Reader Name",
        "MSc Data Science and Business Analytics",
    ],
    date_line="University of Amsterdam  ·  Month 2026",
)

# 2. Section divider layout
d.section_slide("1", "Section kicker", "Section Title Goes Here",
                blurb="One-line framing of what this section delivers.")

# 3. Content layout — bullets + takeaway
s = d.content("Content layout", "Slide Title in Georgia Serif",
              subtitle="Optional one-line subtitle in slate italic")
d.bullets(s, 0.7, 1.95, 7.2, [
    {"t": "Top-level point uses the red Amsterdam-cross bullet.", "bold": False},
    {"t": "Keep each line to one idea; aim for 4–6 lines per slide.", },
    {"t": "Sub-point uses an en-dash marker.", "lvl": 1},
    {"t": "Numbers and named results carry the argument.", },
], size=16, gap=11)
d.stat(s, 8.3, 2.1, 4.2, "0.267", "Headline statistic", sub="units / context")
d.stat(s, 8.3, 3.6, 4.2, "−14%", "Second statistic", value_color=RED_DARK,
       sub="versus baseline")
d.takeaway(s, 0.7, 6.0, 7.2, "One-sentence takeaway in a soft red box — the single "
           "thing the audience should remember from this slide.")

# 4. Two-column / image layout
s = d.content("Two-column layout", "Visual on One Side, Text on the Other")
add_rect(s, 0.7, 2.0, 6.0, 3.6, fill=GREY200)
add_text(s, 0.7, 3.6, 6.0, 0.5, [[("[ figure / chart ]",
         {"font": "Calibri", "size": 14, "italic": True, "color": SLATE})]],
         align=PP_ALIGN.CENTER)
d.bullets(s, 7.1, 2.1, 5.5, [
    {"t": "Pair every visual with a short read-out.", "bold": True},
    {"t": "Say what the picture shows before why it matters."},
    {"t": "Cards and stat call-outs replace dense tables."},
], size=15, gap=10)
d.card(s, 7.1, 4.4, 2.65, 1.5, "Card A", "Short supporting block of text for a "
       "grouped idea.")
d.card(s, 9.95, 4.4, 2.65, 1.5, "Card B", "A second card keeps parallel ideas "
       "visually balanced.")

# 5. Closing layout
d.closing_slide("Thank you", ["Questions and discussion welcome.",
                "Backup slides follow the conclusion."],
                "name@uva.nl")

out = os.path.join(HERE, "UvA_Thesis_Template.pptx")
d.save(out)
print("saved", out, "slides:", len(d.prs.slides._sldIdLst))
