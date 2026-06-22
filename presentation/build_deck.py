# -*- coding: utf-8 -*-
"""Build the full MSc thesis defense deck (concept), revised.

Register: formal academic, third person, no contractions.
Punctuation: no em dashes or en dashes anywhere. Ranges use the word "to".
Audience: the jury has NOT read the thesis, so every term is defined on a slide.
"""
import os
import csv
from uva_deck import (Deck, add_text, add_image, add_rect, add_line,
                      PP_ALIGN, MSO_ANCHOR, MSO_SHAPE,
                      RED, RED_DARK, RED_50, RED_15, RED_08, BLACK, INK, SLATE,
                      GREY500, GREY400, GREY300, GREY200, WHITE, HEAD, BODY, ASSETS, SW, SH)

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(ASSETS, n)

d = Deck()

# =====================================================================
# TITLE
# =====================================================================
d.title_slide(
    title="Forecasting Bank Lending-Rate Adjustments in the Euro Area:\n"
          "Machine Learning versus Econometric Benchmarks",
    subtitle="An out-of-sample comparison of econometric and machine-learning models "
             "for the monthly change in euro-area bank lending rates.",
    meta_lines=[
        "Vedarth Mittal   ·   Student number 14167336",
        "Supervisor: Prof. dr. S.I. (Ilker) Birbil",
        "Second reader: Rob Goedhart",
        "MSc Data Science and Business Analytics",
    ],
    date_line="University of Amsterdam  ·  Faculty of Economics and Business  ·  2026",
)

# =====================================================================
# OUTLINE
# =====================================================================
s = d.content("Outline", "Outline of the presentation")
items = [
    ("Motivation and research question",
     "Why the monthly euro-area lending-rate adjustment is difficult to predict, and the question this study asks."),
    ("Data and prediction target",
     "A monthly panel of 19 euro-area countries, and the precise quantity the models predict."),
    ("Models and evaluation",
     "The suite of models, the out-of-sample design, and the measures of predictive accuracy."),
    ("Results",
     "Predictive accuracy, the most important predictors, and joint two-target modelling."),
    ("Discussion and conclusion",
     "What the findings mean, the limitations that bound them, and the contribution."),
]
y = 1.95
for i, (h, b) in enumerate(items, 1):
    add_text(s, 0.85, y, 0.8, 0.6, [[(f"{i:02d}", {"font": HEAD, "size": 24, "bold": True,
             "color": RED})]])
    add_text(s, 1.7, y + 0.02, 10.8, 0.4, [[(h, {"font": HEAD, "size": 17, "bold": True,
             "color": INK})]])
    add_text(s, 1.7, y + 0.44, 10.8, 0.5, [[(b, {"font": BODY, "size": 13, "color": SLATE})]],
             line_spacing=1.02)
    if i < 5:
        add_line(s, 1.7, y + 0.9, 10.5, color=GREY300, weight=1.0)
    y += 0.98

# =====================================================================
# PART 1
# =====================================================================
d.section_slide("01", "Part one", "Motivation and research question",
                blurb="Why predicting the monthly lending-rate adjustment is both difficult and useful.")

# 1.1 Motivation
s = d.content("Motivation", "One policy rate, divergent lending-rate responses")
add_image(s, A("fig_country_rates.png"), 0.6, 1.95, w=7.95)
d.bullets(s, 8.85, 2.05, 3.75, [
    {"t": "The ECB sets a single policy rate for the entire euro area."},
    {"t": "Firms and households borrow at bank lending rates, not at the policy rate."},
    {"t": "These lending rates differ across countries in both level and speed of adjustment.",
     "color": RED_DARK},
], size=13.5, gap=10)
d.takeaway(s, 8.85, 4.75, 3.75,
           "Transmission from the policy rate to bank lending rates, called pass-through, is "
           "partial, delayed, and uneven. The current policy move alone does not determine "
           "this month's change.", label="PASS-THROUGH", h=1.85)

# 1.2 Gap
s = d.content("Positioning", "A gap between explanation and prediction")
d.card(s, 0.7, 2.05, 5.75, 2.7, "Pass-through econometrics",
       "Error-correction models estimate how a lending rate tracks a reference rate over the "
       "long run. They are built to explain that relationship. They are rarely evaluated on "
       "whether they predict next month's change.", head_color=SLATE, fill=GREY200)
d.card(s, 6.85, 2.05, 5.75, 2.7, "Machine learning for macro forecasting",
       "Flexible models have improved macro-financial forecasting, principally for inflation. "
       "To the best of our knowledge, they have not previously been used to forecast euro-area "
       "bank lending-rate changes out of sample. The closest study, Reimers and Michaelis "
       "(2025), decomposes lending-rate movements using credit-level data rather than "
       "forecasting the aggregate change.", head_color=RED, fill=RED_08)
d.takeaway(s, 0.7, 5.15, 11.9,
           "Neither literature establishes how accurately euro-area lending-rate changes can be "
           "predicted out of sample. This study evaluates both traditions on the same "
           "prediction task.", label="THE GAP", h=1.0)

# 1.3 Research question
s = d.content("Research question", "Research question and sub-questions")
add_rect(s, 0.7, 1.95, 11.9, 1.4, fill=RED_08)
add_rect(s, 0.7, 1.95, 0.09, 1.4, fill=RED)
add_text(s, 0.95, 2.12, 11.4, 1.15, [[(
    "To what extent do nonlinear machine-learning models improve out-of-sample predictive "
    "accuracy for monthly euro-area bank lending-rate changes, relative to linear and "
    "econometric benchmarks, and which observable features are most important for their "
    "predictions?", {"font": HEAD, "size": 16, "italic": True, "color": INK})]], line_spacing=1.12)
subs = [
    ("SQ1", "Predictive accuracy", "Do flexible models lower out-of-sample prediction error, "
     "in particular around ECB policy-rate changes?"),
    ("SQ2", "Interpretation", "Which policy, macroeconomic, and banking-sector features are "
     "most important for the predictions?"),
    ("SQ3", "Joint modelling", "Does predicting the corporate and household rates together "
     "improve on predicting each separately?"),
]
x = 0.7
for tag, h, b in subs:
    add_rect(s, x, 3.7, 3.83, 2.15, fill=GREY200)
    add_rect(s, x, 3.7, 3.83, 0.07, fill=RED)
    add_text(s, x + 0.22, 3.87, 3.4, 0.4, [[(tag, {"font": BODY, "size": 12, "bold": True,
             "color": RED, "spacing": 1.5})]])
    add_text(s, x + 0.22, 4.23, 3.4, 0.4, [[(h, {"font": HEAD, "size": 15.5, "bold": True,
             "color": INK})]])
    add_text(s, x + 0.22, 4.72, 3.45, 1.1, [[(b, {"font": BODY, "size": 12.5, "color": SLATE})]],
             line_spacing=1.05)
    x += 4.03

# =====================================================================
# PART 2
# =====================================================================
d.section_slide("02", "Part two", "Data and prediction target",
                blurb="A monthly panel of 19 euro-area countries, and the quantity the models predict.")

# 2.1 Data
s = d.content("Data", "A monthly panel of 19 euro-area countries")
for i, (v, l, sub) in enumerate([
    ("19", "euro-area countries", "Croatia excluded; euro adopted in 2023"),
    ("276", "months per country", "January 2003 to December 2025"),
    ("5,244", "country-month observations", "missing values are kept, not removed"),
]):
    d.stat(s, 0.85 + i * 4.0, 2.0, 3.85, v, l, sub=sub, vsize=40)
add_line(s, 0.85, 3.5, 11.6, color=GREY300, weight=1.0)
add_text(s, 0.85, 3.65, 11.6, 0.4, [[("Sources, combined onto one monthly timeline",
         {"font": HEAD, "size": 15, "bold": True, "color": INK})]])
cards = [
    ("ECB", "Lending rates, policy rate, Euribor, sovereign yields, banking concentration"),
    ("Eurostat", "Inflation (HICP), unemployment, GDP growth"),
    ("World Bank", "Non-performing-loan ratio, bank capital ratio (annual)"),
]
x = 0.85
for h, b in cards:
    d.card(s, x, 4.15, 3.8, 1.85, h, b, head_color=RED, fill=GREY200)
    x += 3.95
d.takeaway(s, 0.85, 6.12, 11.6,
           "Each series is assigned to a month only if it was publicly available at the start "
           "of that month, so that no prediction uses information from the future.",
           label="INFORMATION TIMING", h=0.78)

# 2.2 Target
s = d.content("Prediction target", "The target is the monthly change, not the level")
add_text(s, 0.7, 1.9, 12.0, 0.55, [[(
    "For each country and month, the models predict the change in the lending rate from the "
    "previous month, measured in percentage points (pp).",
    {"font": BODY, "size": 15.5, "color": INK})]], line_spacing=1.1)
# worked example card
add_rect(s, 0.7, 2.75, 6.05, 1.95, fill=RED_08)
add_rect(s, 0.7, 2.75, 0.09, 1.95, fill=RED)
add_text(s, 0.95, 2.9, 5.7, 0.4, [[("WORKED EXAMPLE: Netherlands, corporate rate",
         {"font": BODY, "size": 11.5, "bold": True, "color": RED, "spacing": 1.0})]])
for i, (lab, val) in enumerate([("December 2022", "2.95%"), ("January 2023", "3.08%")]):
    add_text(s, 0.98, 3.3 + i*0.42, 4.5, 0.4, [[(lab, {"font": BODY, "size": 14, "color": INK})]])
    add_text(s, 5.05, 3.3 + i*0.42, 1.4, 0.4, [[(val, {"font": HEAD, "size": 14.5, "bold": True,
             "color": INK})]], align=PP_ALIGN.RIGHT)
add_line(s, 0.98, 4.18, 5.45, color=RED_50, weight=1.0)
add_text(s, 0.98, 4.28, 4.0, 0.4, [[("Target for January 2023", {"font": BODY, "size": 14,
         "bold": True, "color": INK})]])
add_text(s, 4.7, 4.24, 1.75, 0.4, [[("+0.13 pp", {"font": HEAD, "size": 17, "bold": True,
         "color": RED_DARK})]], align=PP_ALIGN.RIGHT)
# why change not level
d.card(s, 0.7, 4.95, 6.05, 1.55, "Why the change, and not the level?",
       "The level is highly persistent: next month's rate is close to this month's, so the "
       "level is easy but uninformative to predict. The monthly change is what reflects "
       "pass-through, and it is the harder, more useful quantity.", head_color=RED_DARK,
       fill=GREY200)
# scale
add_text(s, 7.1, 2.75, 5.5, 0.7, [[("Typical monthly change across the panel",
         {"font": HEAD, "size": 14.5, "bold": True, "color": INK})],
         [("standard deviation over all countries, 2003 to 2025",
           {"font": BODY, "size": 11.5, "italic": True, "color": SLATE})]], space_after=1)
d.stat(s, 7.1, 3.55, 3.0, "0.25 pp", "Corporate rate (NFC)", vsize=30, sub="primary target")
d.stat(s, 9.95, 3.55, 2.6, "0.12 pp", "Household rate", vsize=30, sub="secondary target")
d.takeaway(s, 7.1, 5.0, 5.5,
           "Corporate rates move about twice as much from month to month as household rates. "
           "This sets the scale against which prediction errors are judged.", h=1.5)

# 2.3 Predictors
s = d.content("Predictors", "Four predictor families and the policy-rate path")
groups = [
    ("Monetary and money market", "Policy rate, 3-month Euribor and its volatility, negative-rate-era indicator"),
    ("Wider economy", "Inflation (HICP), unemployment, GDP growth, credit depth (loan-to-GDP)"),
    ("Banking sector", "Concentration (HHI), non-performing-loan ratio, bank capital ratio"),
    ("Sovereign risk", "Spread of the country's government-bond yield over Germany's"),
]
y = 2.0
for h, b in groups:
    add_rect(s, 0.7, y, 0.16, 0.62, fill=RED)
    add_text(s, 1.0, y - 0.02, 5.8, 0.4, [[(h, {"font": HEAD, "size": 14.5, "bold": True,
             "color": INK})]])
    add_text(s, 1.0, y + 0.34, 5.8, 0.4, [[(b, {"font": BODY, "size": 11.5, "color": SLATE})]])
    y += 0.84
add_rect(s, 7.0, 2.0, 5.6, 3.4, fill=GREY200)
add_text(s, 7.25, 2.16, 5.2, 0.4, [[("Why the policy path is lagged",
         {"font": HEAD, "size": 15, "bold": True, "color": RED_DARK})]])
add_text(s, 7.25, 2.6, 5.2, 0.7, [[("A rise of 0.50 pp in April reappears for three months, "
         "so a lending-rate move can be linked to a policy change up to three months earlier:",
         {"font": BODY, "size": 12.5, "color": INK})]], line_spacing=1.05)
rows = [("April", "Δpₜ", "+0.50"), ("May", "Δpₜ₋₁", "+0.50"),
        ("June", "Δpₜ₋₂", "+0.50"), ("July", "Δpₜ₋₃", "+0.50")]
yy = 3.58
for mth, sym, val in rows:
    add_text(s, 7.25, yy, 2.0, 0.3, [[(mth, {"font": BODY, "size": 12.5, "color": INK})]])
    add_text(s, 9.1, yy, 1.6, 0.3, [[(sym, {"font": HEAD, "size": 13, "italic": True, "color": SLATE})]])
    add_text(s, 11.0, yy, 1.4, 0.3, [[(val, {"font": HEAD, "size": 12.5, "bold": True,
             "color": RED_DARK})]], align=PP_ALIGN.RIGHT)
    yy += 0.40
d.takeaway(s, 0.7, 5.6, 11.9,
           "Every predictor uses only information available before the predicted month. The one "
           "exception is the current policy-rate change: the ECB decision is known at the start "
           "of the month, whereas lending rates respond over the weeks that follow.",
           label="INFORMATION SET", h=0.95)

# =====================================================================
# PART 3
# =====================================================================
d.section_slide("03", "Part three", "Models and evaluation",
                blurb="The model suite, the out-of-sample design, and the measures of accuracy.")

# 3.1 Model suite
s = d.content("Model suite", "Eight models, ordered by flexibility")
add_text(s, 0.7, 1.6, 11.9, 0.3, [[("The comparison is organised by flexibility, not by "
         "methodological label.", {"font": BODY, "size": 13, "italic": True, "color": SLATE})]])
def col(x, w, head, sub, models, fill, hc):
    add_rect(s, x, 2.1, w, 3.1, fill=fill)
    add_rect(s, x, 2.1, w, 0.08, fill=hc)
    add_text(s, x + 0.2, 2.27, w - 0.4, 0.4, [[(head, {"font": HEAD, "size": 15, "bold": True,
             "color": hc})]])
    add_text(s, x + 0.2, 2.69, w - 0.4, 0.5, [[(sub, {"font": BODY, "size": 11, "italic": True,
             "color": SLATE})]], line_spacing=1.0)
    yy = 3.32
    for m, tag in models:
        add_text(s, x + 0.2, yy, w - 0.4, 0.35,
                 [[("▪  ", {"font": BODY, "size": 12, "bold": True, "color": hc}),
                   (m, {"font": BODY, "size": 13, "bold": True, "color": INK}),
                   (f"   {tag}" if tag else "", {"font": BODY, "size": 10.5, "color": GREY500})]])
        yy += 0.44
col(0.7, 5.0, "Benchmarks", "A naive constant plus linear models",
    [("ZeroChange", "naive constant"), ("Policy-lag OLS", "country fixed effects"),
     ("ECM, policy rate", "pass-through"), ("ECM, Euribor", "funding cost")],
    GREY200, SLATE)
col(5.95, 2.95, "Linear ML", "Regularised, still linear",
    [("ElasticNet", "L1 and L2")], RED_08, RED)
add_text(s, 6.15, 3.85, 2.55, 1.2, [[("The first machine-learning model, and a reminder that a "
         "machine-learning method can be linear.", {"font": BODY, "size": 11.5, "italic": True,
         "color": SLATE})]], line_spacing=1.08)
col(9.15, 3.45, "Flexible and nonlinear", "Shape learned from data",
    [("EBM", "glass-box"), ("XGBoost", "trees"),
     ("LightGBM", "trees")], GREY200, RED_DARK)
add_text(s, 9.35, 4.62, 3.05, 0.55, [[("A shallow neural network (MLP) is assessed separately "
         "as a robustness comparator.", {"font": BODY, "size": 10.5, "italic": True,
         "color": SLATE})]], line_spacing=1.05)
# flexibility arrow
arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, __import__("pptx").util.Inches(3.7),
                         __import__("pptx").util.Inches(5.55),
                         __import__("pptx").util.Inches(5.9),
                         __import__("pptx").util.Inches(0.18))
arr.shadow.inherit = False; arr.fill.solid(); arr.fill.fore_color.rgb = GREY400
arr.line.fill.background()
add_text(s, 0.7, 5.5, 3.0, 0.3, [[("Linear, transparent", {"font": BODY, "size": 11.5,
         "bold": True, "color": SLATE})]])
add_text(s, 9.7, 5.5, 2.9, 0.3, [[("Flexible, nonlinear", {"font": BODY, "size": 11.5,
         "bold": True, "color": RED_DARK})]], align=PP_ALIGN.RIGHT)
d.takeaway(s, 0.7, 6.05, 11.9,
           "ElasticNet is a machine-learning method, yet it is linear, so it is grouped with "
           "the linear benchmarks. The empirical question is whether flexibility improves "
           "prediction, not whether a model carries the machine-learning label.",
           label="FRAMING", h=0.9)

# 3.2 Evaluation design
s = d.content("Evaluation design", "Out-of-sample evaluation by expanding window")
add_text(s, 0.7, 1.88, 7.6, 0.3, [[("Expanding window: 13 annual out-of-sample folds, 2013 to 2025",
         {"font": HEAD, "size": 14, "bold": True, "color": INK})]])
x0, x1 = 0.95, 7.55
t0, t1 = 2003, 2026
xt = lambda yr: x0 + (x1 - x0) * (yr - t0) / (t1 - t0)
rows = [2013, 2014, 2015, "gap", 2024, 2025]
yy = 2.4
for yr in rows:
    if yr == "gap":
        cx = xt(2013)
        for k in range(3):
            add_rect(s, cx, yy + 0.02 + k * 0.06, 0.045, 0.045, fill=GREY500)
        add_text(s, cx + 0.22, yy - 0.02, 3.2, 0.3, [[("folds 2016 to 2023 omitted here",
                 {"font": BODY, "size": 10, "italic": True, "color": GREY500})]])
        yy += 0.32
        continue
    add_rect(s, xt(t0), yy, xt(yr) - xt(t0), 0.21, fill=GREY400)
    add_rect(s, xt(yr), yy, xt(yr + 1) - xt(yr), 0.21, fill=RED)
    add_text(s, x1 + 0.2, yy + 0.0, 1.3, 0.3, [[(f"predict {yr}", {"font": BODY, "size": 10.5,
             "color": SLATE})]])
    yy += 0.4
# inner-validation cue on the last drawn row
add_text(s, x0, yy + 0.04, 2.0, 0.3, [[("2003", {"font": BODY, "size": 10, "color": GREY500})]])
add_text(s, xt(2025) - 0.15, yy + 0.04, 1.0, 0.3, [[("2025", {"font": BODY, "size": 10,
         "color": GREY500})]])
# legend
add_rect(s, x0, yy + 0.42, 0.32, 0.16, fill=GREY400)
add_text(s, x0 + 0.42, yy + 0.38, 3.0, 0.3, [[("training block (the past)",
         {"font": BODY, "size": 10.5, "color": SLATE})]])
add_rect(s, x0 + 3.3, yy + 0.42, 0.32, 0.16, fill=RED)
add_text(s, x0 + 3.72, yy + 0.38, 3.0, 0.3, [[("test year (out of sample)",
         {"font": BODY, "size": 10.5, "color": RED_DARK})]])
princ = [
    ("Expanding window", "Train on every month before a test year, then predict that year. "
     "The window grows one year at a time."),
    ("Nested hyperparameter tuning", "Hyperparameters are chosen on inner validation years "
     "inside each training block. The test year is never used to tune."),
    ("No information leakage", "Imputation values, scaling, and the long-run rate relationship "
     "are estimated on the training block only."),
]
yy2 = 1.95
for h, b in princ:
    d.card(s, 8.5, yy2, 4.1, 1.45, h, b, head_color=RED, fill=GREY200)
    yy2 += 1.55
d.takeaway(s, 0.7, 5.55, 7.5,
           "All models share the same target, predictors, and test design, so any difference "
           "in accuracy reflects the model and not the evaluation.", label="COMPARABILITY", h=1.0)

# 3.3 Metrics (NEW)
s = d.content("Evaluation metrics", "How predictive accuracy is measured")
mcards = [
    ("Naive benchmark: ZeroChange", "Predicts no change every month. It is the reference "
     "that every model must beat, and it is already strong because monthly changes are small."),
    ("Action window", "The month of an ECB policy change and the three months that follow, "
     "when lending rates adjust. 986 of the 2,926 scored observations fall in these windows."),
    ("Primary metric: action-window RMSE", "Root mean squared error on the action-window "
     "months, in percentage points. Lower is better. All-month RMSE is reported as a secondary view."),
    ("Skill score: out-of-sample R squared", "R2_OS = 1 minus MSE(model) divided by "
     "MSE(ZeroChange). A positive value means the model is more accurate than the naive benchmark."),
]
pos = [(0.7, 2.05), (6.85, 2.05), (0.7, 4.15), (6.85, 4.15)]
for (px, py), (h, b) in zip(pos, mcards):
    d.card(s, px, py, 5.75, 1.85, h, b, head_color=RED, fill=GREY200)
d.takeaway(s, 0.7, 6.2, 11.9,
           "All measures are reported separately for corporate and household rates. The two "
           "targets are never combined into a single figure.", label="REPORTING", h=0.7)

# =====================================================================
# PART 4
# =====================================================================
d.section_slide("04", "Part four", "Results",
                blurb="Predictive accuracy, the most important predictors, and joint modelling.")

def metric_note(slide, x, y):
    add_text(slide, x, y, 7.8, 0.3, [[("Primary metric: action-window RMSE (pp). Naive "
             "benchmark: ZeroChange, shown as the dashed line.",
             {"font": BODY, "size": 11, "italic": True, "color": SLATE})]])

# 4.1 Corporate
s = d.content("Results: predictive accuracy (SQ1)",
              "Corporate rates: linear models are most accurate")
add_image(s, A("fig_scalar_nfc.png"), 0.55, 1.92, w=7.95)
metric_note(s, 0.6, 6.25)
d.stat(s, 8.9, 2.05, 3.7, "0.267", "ElasticNet action-window RMSE",
       sub="lowest of the single-target models", vsize=37)
d.stat(s, 8.9, 3.5, 3.7, "0.262", "out-of-sample R squared vs ZeroChange",
       value_color=RED_DARK, sub="26% lower squared error", vsize=37)
d.takeaway(s, 8.9, 5.05, 3.7,
           "The flexible tree models (EBM, XGBoost, LightGBM) are no more accurate than the "
           "linear ElasticNet. The most accurate model is linear.", label="READ-OUT", h=1.5)

# 4.2 Household
s = d.content("Results: predictive accuracy (SQ1)",
              "Household rates: the simplest model is most accurate")
add_image(s, A("fig_scalar_hh.png"), 0.55, 1.92, w=7.95)
metric_note(s, 0.6, 6.25)
d.stat(s, 8.9, 2.05, 3.7, "0.123", "Policy-lag OLS action-window RMSE",
       sub="lowest of the single-target models", vsize=37)
d.takeaway(s, 8.9, 3.45, 3.7,
           "For household rates the flexible models perform worst. XGBoost only matches the "
           "naive benchmark, and LightGBM is less accurate than predicting no change.",
           label="READ-OUT", h=1.7)
add_text(s, 8.9, 5.45, 3.7, 0.9, [[("On both targets, greater flexibility does not improve "
         "out-of-sample accuracy.", {"font": HEAD, "size": 15.5, "bold": True, "italic": True,
         "color": RED_DARK})]], line_spacing=1.06)

# 4.3 Regime
s = d.content("Results: when models help (SQ1)",
              "Accuracy falls during the 2022 to 2023 tightening")
add_image(s, A("fig_regime_nfc.png"), 0.55, 1.95, w=7.3)
d.bullets(s, 8.15, 2.0, 4.5, [
    {"t": "In calmer periods, the linear ElasticNet beats the naive benchmark, with the "
          "flexible XGBoost between the two."},
    {"t": "In the unseen 2022 to 2023 tightening, every error rises, and XGBoost degrades "
          "more than ElasticNet, approaching the naive benchmark.", "color": RED_DARK},
    {"t": "The linear model stays more robust out of regime; the added flexibility loses "
          "ground when conditions shift."},
], size=13, gap=11)
d.takeaway(s, 8.15, 4.95, 4.5,
           "The difficulty in the tightening is extrapolation into a regime absent from "
           "training, where a disciplined linear structure generalises better.",
           label="INTERPRETATION", h=1.45)

# 4.4 Interpretation SQ2
s = d.content("Results: interpretation (SQ2)",
              "A few predictors drive most of the forecast")
add_image(s, A("fig_features_nfc.png"), 0.55, 2.18, w=7.7)
add_text(s, 0.6, 1.9, 7.6, 0.3, [[("Global feature importance, corporate rates (NFC), EBM",
         {"font": BODY, "size": 11.5, "italic": True, "color": SLATE})]])
d.bullets(s, 8.5, 2.0, 4.2, [
    {"t": "For corporate rates, the rate's own recent history is the most important predictor.",
     "bold": True, "color": RED_DARK},
    {"t": "Next come the negative-rate-era indicator and the 3-month Euribor, then the recent "
          "policy-rate path."},
    {"t": "Banking-structure and sovereign variables rank low."},
    {"t": "Own recent history ranks first across all four models for corporate rates. For "
          "household rates, the policy-rate path and short-term rates lead instead."},
], size=12.5, gap=9)
d.takeaway(s, 8.5, 5.25, 4.2,
           "EBM provides this directly: its per-feature curves are read from the fitted model. "
           "For the tree models, importance is measured with SHAP.", label="GLASS-BOX", h=1.3)

# 4.5 Joint SQ3
s = d.content("Results: joint modelling (SQ3)", "Joint estimation improves household accuracy")
add_image(s, A("fig_joint.png"), 0.55, 2.0, w=7.2)
d.bullets(s, 8.0, 2.0, 4.7, [
    {"t": "A joint MultiTask ElasticNet predicts both rates at once and shares structure across them."},
    {"t": "Household action-window RMSE falls by about 12 percent. The corporate change is "
          "almost unaffected.", "bold": True, "color": RED_DARK},
    {"t": "A controlled six-step comparison shows the gain appears only at genuine joint "
          "estimation, not from adding the other target's history to separate models."},
], size=12.5, gap=10)
d.takeaway(s, 8.0, 5.0, 4.7,
           "Borrowing strength from the corporate signal stabilises the noisier household "
           "equation. The gain comes from the joint structure, not from added flexibility.",
           label="WHY", h=1.7)

# 4.6 Robustness
s = d.content("Results: robustness", "The main result holds under harder checks")
d.card(s, 0.7, 2.05, 5.75, 2.8, "More extensive tuning",
       "XGBoost was retuned with Optuna and with MARSopt, eight trials per fold, against the "
       "original grid. For corporate rates the additional search does not improve on the grid. "
       "For household rates it remains well behind the linear benchmark.",
       head_color=RED, fill=GREY200)
d.card(s, 6.85, 2.05, 5.75, 2.8, "Shallow neural network",
       "A multilayer perceptron is far less accurate than every benchmark on both targets, and "
       "its accuracy varies substantially across random seeds. Added capacity does not help at "
       "this sample size.", head_color=RED, fill=GREY200)
d.takeaway(s, 0.7, 5.15, 11.9,
           "Across tuning strategies, random seeds, and both targets, the flexible nonlinear "
           "models do not overturn the linear and econometric benchmarks.", label="BOTTOM LINE", h=1.0)

# =====================================================================
# PART 5
# =====================================================================
d.section_slide("05", "Part five", "Discussion and conclusion",
                blurb="What the findings mean, the limitations that bound them, and the contribution.")

# 5.1 Answers
s = d.content("Discussion", "Answers to the research questions")
ans = [
    ("SQ1", "Predictive accuracy", "No. The nonlinear models do not improve out-of-sample "
     "accuracy. The most accurate single-target model is ElasticNet for corporate rates and a "
     "simple policy-lag fixed-effects regression for household rates."),
    ("SQ2", "Interpretation", "For corporate rates, the rate's own recent history is the most "
     "important predictor across all models. For household rates, the policy-rate path and "
     "short-term rates lead instead. Banking-structure variables rank low throughout."),
    ("SQ3", "Joint modelling", "Yes, for household rates: joint estimation lowers their error "
     "by about 12 percent. For corporate rates the gain is negligible."),
]
y = 2.05
for tag, h, b in ans:
    add_rect(s, 0.7, y, 1.15, 1.3, fill=RED_08)
    add_text(s, 0.7, y + 0.38, 1.15, 0.5, [[(tag, {"font": HEAD, "size": 18, "bold": True,
             "color": RED})]], align=PP_ALIGN.CENTER)
    add_text(s, 2.1, y + 0.04, 10.4, 0.4, [[(h, {"font": HEAD, "size": 16, "bold": True,
             "color": INK})]])
    add_text(s, 2.1, y + 0.5, 10.4, 0.9, [[(b, {"font": BODY, "size": 13, "color": SLATE})]],
             line_spacing=1.05)
    y += 1.52

# 5.2 Why flexibility does not help
s = d.content("Discussion", "Why greater flexibility does not improve accuracy here")
d.bullets(s, 0.7, 2.0, 11.9, [
    {"t": "The target is close to a random walk. The monthly change is small and largely "
          "unpredictable, so the naive benchmark is already strong and there is little "
          "systematic structure for flexibility to exploit.", "bold": True},
    {"t": "The usable signal is concentrated in a few variables with broadly monotone effects. "
          "A regularised-linear model captures it efficiently; nonlinearity adds variance "
          "without reducing bias."},
    {"t": "The sample is moderate and the regime shifts. Flexible models need more data to "
          "estimate nonlinear effects reliably, and they extrapolate poorly into the unseen "
          "2022 to 2023 tightening."},
], size=14.5, gap=13)
d.takeaway(s, 0.7, 5.35, 11.9,
           "This contrasts with inflation forecasting, where nonlinear machine learning often "
           "helps. The value of flexibility is task-dependent: it requires a rich and stable "
           "signal, which this monthly target does not provide.", label="RELATION TO PRIOR WORK", h=1.05)

# 5.3 Limitations and implications
s = d.content("Limitations", "Limitations and what they imply")
add_rect(s, 0.7, 1.95, 11.9, 0.45, fill=BLACK)
add_text(s, 0.9, 2.04, 5.0, 0.3, [[("Limitation", {"font": BODY, "size": 12.5, "bold": True,
         "color": WHITE})]])
add_text(s, 5.95, 2.04, 6.0, 0.3, [[("Implication for the findings", {"font": BODY, "size": 12.5,
         "bold": True, "color": WHITE})]])
lim = [
    ("Compact hyperparameter grids (Optuna and MARSopt added as checks).",
     "The claim is bounded: under a fair, conservative search, flexibility yields no premium. "
     "A far larger search might narrow the gap, although the robustness checks did not."),
    ("Differences among the leading models are small and are not significance-tested.",
     "The robust conclusion is the qualitative one. The exact ranking among the top models "
     "should not be over-interpreted."),
    ("Annual banking variables are lagged and carried forward.",
     "Their predictive role is understated by measurement timing. SQ2 holds for these "
     "variables as measured, not necessarily for better-timed bank data."),
    ("Interpretation uses the final fold; the design is predictive, not causal.",
     "Importances show which variables the models rely on, not why rates move. The ranking is "
     "stable across models, so the qualitative conclusion is robust."),
]
yy = 2.4
for L, I in lim:
    add_rect(s, 0.7, yy, 11.9, 0.95, fill=GREY200)
    add_rect(s, 0.7, yy, 0.06, 0.95, fill=RED)
    add_text(s, 0.9, yy + 0.12, 4.9, 0.85, [[(L, {"font": BODY, "size": 12, "bold": True,
             "color": INK})]], line_spacing=1.03)
    add_text(s, 5.95, yy + 0.12, 6.5, 0.85, [[(I, {"font": BODY, "size": 12, "color": SLATE})]],
             line_spacing=1.03)
    yy += 1.02

# 5.4 Conclusion
s = d.content("Conclusion", "Conclusion and contribution")
d.bullets(s, 0.7, 2.0, 7.4, [
    {"t": "To the best of our knowledge, the first like-for-like, leakage-controlled, "
          "out-of-sample comparison of econometric and machine-learning models for euro-area "
          "lending-rate changes.", "bold": True},
    {"t": "A clear result: greater flexibility does not improve predictive accuracy on this "
          "target. The most accurate model overall, a joint MultiTask ElasticNet, is itself linear."},
    {"t": "Interpretation is read directly from a glass-box model, supported by SHAP for the "
          "tree models."},
    {"t": "Joint estimation is the one setting where added structure improves accuracy, and "
          "only for household rates."},
], size=13.5, gap=11)
d.stat(s, 8.55, 2.05, 4.0, "0.267", "best single-target corporate RMSE", sub="ElasticNet (linear)", vsize=30)
d.stat(s, 8.55, 3.3, 4.0, "0.123", "best single-target household RMSE", sub="Policy-lag OLS (linear)", vsize=30)
d.stat(s, 8.55, 4.55, 4.0, "0.259 / 0.119", "most accurate overall, corporate / household",
       value_color=RED_DARK, sub="joint MultiTask ElasticNet, also linear", vsize=26)

# Closing
d.closing_slide("Thank you", [
    "Thank you for your attention.",
    "I welcome your questions.",
], "Vedarth Mittal  ·  University of Amsterdam  ·  MSc Data Science and Business Analytics")

# =====================================================================
# APPENDIX
# =====================================================================
d.section_slide("A", "Appendix", "Supporting material")

# A1 full results table
s = d.content("Appendix A1", "Full scalar performance (action-window RMSE)")
def load(target):
    rows = {}
    with open(os.path.join(HERE, "..", "outputs", "tables", f"extended_model_performance_{target}.csv")) as f:
        for r in csv.DictReader(f):
            if r["scope"] == "action_window":
                rows[r["model"]] = (float(r["rmse"]), float(r["r2_os_vs_zero_change"]))
    return rows
order = ["ZeroChange", "PolicyLagFE_OLS", "ECM_policy", "ECM_euribor", "ElasticNet",
         "EBM", "XGBoost", "LightGBM"]
pretty = {"ZeroChange": "ZeroChange", "PolicyLagFE_OLS": "Policy-lag OLS",
          "ECM_policy": "ECM (policy rate)", "ECM_euribor": "ECM (Euribor)", "ElasticNet": "ElasticNet",
          "EBM": "EBM", "XGBoost": "XGBoost", "LightGBM": "LightGBM"}
nfc, hh = load("nfc"), load("hh")
cols = [(0.7, "Model"), (5.0, "NFC RMSE"), (6.9, "NFC R2os"), (9.0, "HH RMSE"), (10.9, "HH R2os")]
yy = 2.05
add_rect(s, 0.7, yy, 11.7, 0.46, fill=BLACK)
for x, t in cols:
    add_text(s, x, yy + 0.09, 2.0, 0.3, [[(t, {"font": BODY, "size": 12.5, "bold": True,
             "color": WHITE})]])
yy += 0.46
best_nfc = min(nfc, key=lambda m: nfc[m][0]); best_hh = min(hh, key=lambda m: hh[m][0])
for i, m in enumerate(order):
    add_rect(s, 0.7, yy, 11.7, 0.42, fill=GREY200 if i % 2 else WHITE)
    msign = lambda v: (("+" if v >= 0 else "−") + f"{abs(v):.3f}")
    vals = [(0.7, pretty[m], m in (best_nfc, best_hh)),
            (5.0, f"{nfc[m][0]:.3f}", m == best_nfc),
            (6.9, msign(nfc[m][1]), m == best_nfc),
            (9.0, f"{hh[m][0]:.3f}", m == best_hh),
            (10.9, msign(hh[m][1]), m == best_hh)]
    for x, t, bold in vals:
        add_text(s, x, yy + 0.08, 2.2, 0.3, [[(t, {"font": BODY, "size": 12.5, "bold": bold,
                 "color": RED_DARK if bold else INK})]])
    yy += 0.42
add_text(s, 0.7, yy + 0.12, 11.7, 0.7, [
    [("Action-window RMSE in percentage points (lower is better). R2os is the out-of-sample "
      "R squared versus ZeroChange. Best per target in red.",
      {"font": BODY, "size": 11.5, "italic": True, "color": SLATE})],
    [("Policy-lag OLS and ECM (Euribor) both round to 0.123 for households; their exact "
      "action-window RMSEs are 0.1226 and 0.1235, so Policy-lag OLS is the more accurate of the two.",
      {"font": BODY, "size": 11.5, "italic": True, "color": SLATE})]], space_after=3,
    line_spacing=1.05)

# A2 ablation
s = d.content("Appendix A2", "Joint-output ablation: where the gain comes from")
steps = [
    ("Original single-target ElasticNet", "0.267", "0.136", False),
    ("Remove pre-specified interactions", "0.263", "0.136", False),
    ("Add cross-target histories", "0.260", "0.136", False),
    ("Genuine joint estimation", "0.259", "0.119", True),
    ("Add target scaling", "0.260", "0.118", False),
]
add_rect(s, 0.7, 2.05, 11.7, 0.46, fill=BLACK)
for x, t in [(0.7, "Step"), (8.0, "NFC RMSE"), (10.4, "HH RMSE")]:
    add_text(s, x, 2.14, 3.0, 0.3, [[(t, {"font": BODY, "size": 12.5, "bold": True, "color": WHITE})]])
yy = 2.51
for i, (lab, n, h, hl) in enumerate(steps):
    add_rect(s, 0.7, yy, 11.7, 0.5, fill=GREY200 if i % 2 else WHITE)
    add_text(s, 0.9, yy + 0.12, 7.0, 0.3, [[(lab, {"font": BODY, "size": 13, "bold": hl,
             "color": RED_DARK if hl else INK})]])
    add_text(s, 8.0, yy + 0.12, 2.0, 0.3, [[(n, {"font": BODY, "size": 13, "color": INK})]])
    add_text(s, 10.4, yy + 0.12, 2.0, 0.3, [[(h, {"font": BODY, "size": 13, "bold": hl,
             "color": RED_DARK if hl else INK})]])
    yy += 0.5
d.takeaway(s, 0.7, yy + 0.2, 11.7,
           "The household improvement appears only at the switch to genuine joint estimation, "
           "and not from adding the other target's features to separate models.",
           label="READING", h=0.95)

out = os.path.join(HERE, "..", "Forecasting_Bank_Lending_Rates__MSc_Defense_Vedarth_Mittal.pptx")
out = os.path.abspath(out)
d.save(out)
print("saved", out, "slides:", len(d.prs.slides._sldIdLst))
