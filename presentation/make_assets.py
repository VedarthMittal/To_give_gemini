# -*- coding: utf-8 -*-
"""Generate UvA-branded visual assets for the MSc thesis defense deck.

Style rules enforced here:
  * No em dashes or en dashes anywhere (ranges written with the word "to").
  * No in-chart titles or informal phrasing; the slide title and read-out
    carry the message. Charts show only data, axes, and neutral labels.
"""
import os
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TAB = os.path.join(ROOT, "outputs", "tables")
ASSETS = os.path.join(HERE, "assets")
os.makedirs(ASSETS, exist_ok=True)

# ---- UvA brand palette ----
RED      = "#BC0031"
RED_DARK = "#840022"
RED_50   = "#DE8098"
RED_15   = "#F5D9E0"
BLACK    = "#1B1918"
GREY500  = "#A8A29F"
GREY400  = "#D7D6D4"
GREY300  = "#E6E5E3"
GREY200  = "#F5F5F3"
SLATE    = "#5B6168"
TEAL     = "#1F6F78"
OCHRE    = "#B07A2E"
INK      = "#2B2A29"

mpl.rcParams.update({
    "font.family": "Calibri",
    "font.size": 15,
    "axes.edgecolor": INK,
    "axes.linewidth": 1.0,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 200,
    "savefig.dpi": 200,
})

def save(fig, name):
    p = os.path.join(ASSETS, name)
    fig.savefig(p, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)
    print("wrote", name)

NONLINEAR = {"EBM", "XGBoost", "LightGBM", "MLP"}
PRETTY = {
    "ZeroChange": "ZeroChange",
    "PolicyLagFE_OLS": "Policy-lag OLS",
    "ECM_policy": "ECM (policy rate)",
    "ECM_euribor": "ECM (Euribor)",
    "ElasticNet": "ElasticNet",
    "EBM": "EBM",
    "XGBoost": "XGBoost",
    "LightGBM": "LightGBM",
}

# =====================================================================
# Logo variants
# =====================================================================
def make_logo():
    im = Image.open(os.path.join(ROOT, "overleaf_thesis", "UvA.jpg")).convert("RGBA")
    px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            px[x, y] = (255, 255, 255, 255) if r + g + b > 300 else (255, 255, 255, 0)
    im.save(os.path.join(ASSETS, "uva_logo_white.png"))
    print("wrote logo variants")

# =====================================================================
# 1. Representative country lending rates against the one policy rate
# =====================================================================
def country_rates():
    p = pd.read_csv(os.path.join(ROOT, "data", "processed", "panel.csv"))
    p["date"] = pd.to_datetime(p["date"])
    series = [("GR", "Greece", RED), ("IT", "Italy", TEAL),
              ("DE", "Germany", SLATE)]
    fig, ax = plt.subplots(figsize=(9.2, 4.9))
    pol = p.groupby("date")["policy_rate"].first()
    ax.plot(pol.index, pol.values, color=BLACK, lw=2.4, ls=(0, (5, 2)), zorder=5,
            label="ECB policy rate (common to all)")
    for code, name, c in series:
        d = p[p.country == code].sort_values("date")
        ax.plot(d["date"], d["lending_rate_nfc"], color=c, lw=2.0, zorder=4,
                label=f"{name}, corporate lending rate")
    ax.set_ylabel("Interest rate (%)", fontsize=13)
    ax.set_xlim(pol.index.min(), pd.Timestamp("2026-03-01"))
    ax.set_ylim(0, 7.8)
    ax.set_axisbelow(True); ax.yaxis.grid(True, color=GREY300, lw=0.8)
    ax.legend(loc="upper right", frameon=False, fontsize=11.5, ncol=1, labelspacing=0.35)
    save(fig, "fig_country_rates.png")

# =====================================================================
# 2. Headline scalar performance bars (NFC and household)
# =====================================================================
def scalar_bars(target, winner, fname):
    df = pd.read_csv(os.path.join(TAB, f"model_performance_{target}.csv"))
    df = df.sort_values("action_window_rmse", ascending=True).reset_index(drop=True)
    zc = df.loc[df.model == "ZeroChange", "action_window_rmse"].iloc[0]
    labels = [PRETTY[m] for m in df.model]
    vals = df.action_window_rmse.values
    y = np.arange(len(df))[::-1]

    fig, ax = plt.subplots(figsize=(8.6, 4.7))
    colors = []
    for m in df.model:
        colors.append(RED if m == winner else (GREY400 if m == "ZeroChange" else SLATE))
    bars = ax.barh(y, vals, color=colors, height=0.66, zorder=3)
    ax.axvline(zc, color=GREY500, ls=(0, (4, 3)), lw=1.4, zorder=2)
    ax.text(zc, len(df) - 0.30, "  naive benchmark", color=GREY500,
            fontsize=11.5, va="center", ha="left", style="italic")
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=13.5)
    for yi, m in zip(y, df.model):
        if m in NONLINEAR:
            ax.annotate("×", xy=(0, yi), xycoords=("axes fraction", "data"),
                        xytext=(-86, 0), textcoords="offset points",
                        color=RED, fontsize=12.5, va="center", ha="center",
                        fontweight="bold", annotation_clip=False)
    for b, v, m in zip(bars, vals, df.model):
        ax.text(v + 0.004, b.get_y() + b.get_height() / 2, f"{v:.3f}",
                va="center", ha="left", fontsize=12.5,
                fontweight="bold" if m == winner else "normal",
                color=RED_DARK if m == winner else INK)
    ax.set_xlim(0, max(vals) * 1.17)
    ax.set_xlabel("Action-window RMSE in percentage points (lower is better)", fontsize=12.5)
    ax.tick_params(axis="x", labelsize=11)
    ax.set_axisbelow(True); ax.xaxis.grid(True, color=GREY300, lw=0.8)
    fig.text(0.99, -0.02, "×  flexible / nonlinear model", ha="right",
             fontsize=10.5, color=RED, style="italic")
    save(fig, fname)

# =====================================================================
# 3. Joint-output: separate vs joint ElasticNet
# =====================================================================
def joint_bars():
    d = pd.read_csv(os.path.join(TAB, "multioutput_ablation_decomposition.csv"))
    d = d[d.scope == "action_window"]
    val = lambda t, m: d[(d.target == t) & (d.model == m)].rmse.iloc[0]
    targets = ["Corporate (NFC)", "Household"]
    scalar = [val("nfc", "OriginalScalarElasticNet"), val("hh", "OriginalScalarElasticNet")]
    joint = [val("nfc", "MultiTaskElasticNet"), val("hh", "MultiTaskElasticNet")]
    x = np.arange(len(targets)); w = 0.34
    fig, ax = plt.subplots(figsize=(7.8, 4.7))
    ax.bar(x - w/2, scalar, w, label="Separate single-target ElasticNet", color=SLATE, zorder=3)
    ax.bar(x + w/2, joint, w, label="Joint MultiTask ElasticNet", color=RED, zorder=3)
    for xi, s, j in zip(x, scalar, joint):
        for vx, vv in [(xi - w/2, s), (xi + w/2, j)]:
            ax.text(vx, vv + 0.004, f"{vv:.3f}", ha="center", va="bottom",
                    fontsize=12.5, fontweight="bold", color=INK)
        pct = (j - s) / s * 100  # negative means lower error
        lbl = ("−" if pct < 0 else "+") + f"{abs(pct):.0f}%"
        ax.text(xi, max(s, j) + 0.024, lbl, ha="center",
                fontsize=14, fontweight="bold", color=RED_DARK)
    ax.set_xticks(x); ax.set_xticklabels(targets, fontsize=13.5, fontweight="bold")
    ax.set_ylabel("Action-window RMSE (pp)", fontsize=12.5)
    ax.set_ylim(0, max(scalar) * 1.22)
    ax.set_axisbelow(True); ax.yaxis.grid(True, color=GREY300, lw=0.8)
    ax.legend(loc="upper right", frameon=False, fontsize=11.5)
    save(fig, "fig_joint.png")

# =====================================================================
# 4. Feature importance (NFC, EBM glass-box)
# =====================================================================
SEM_GROUPS = [
    ("Own lending-rate history", RED_DARK),
    ("Policy-rate path",        RED),
    ("Market and macro",        SLATE),
    ("Banking and sovereign",   GREY500),
    ("Rate regime",             GREY400),
]
GCOLOR = dict(SEM_GROUPS)
FEAT_LABEL = {
    "lending_rate_nfc_lag1": "Corporate rate, previous month",
    "dlending_rate_nfc_lag1": "Corporate rate change, previous month",
    "lending_rate_hh_lag1": "Household rate, previous month",
    "is_zlb_era": "Negative-rate era indicator",
    "euribor_3m_lag1": "3-month Euribor (lagged)",
    "euribor_vol_lag1": "Euribor volatility (lagged)",
    "dpolicy_rate": "Policy-rate change, current month",
    "dpolicy_rate_lag1": "Policy-rate change, 1 month earlier",
    "dpolicy_rate_lag2": "Policy-rate change, 2 months earlier",
    "dpolicy_rate_lag3": "Policy-rate change, 3 months earlier",
    "policy_rate_lag1": "Policy-rate level (lagged)",
    "hicp_yoy_lag1": "Inflation, HICP (lagged)",
    "log_loan_to_gdp_lag1": "Credit depth, loan-to-GDP (lagged)",
    "sovereign_spread_lag1": "Sovereign spread (lagged)",
}

def sem_group(f):
    if f.startswith("lending_rate") or f.startswith("dlending_rate"):
        return "Own lending-rate history"
    if f.startswith("dpolicy_rate") or f.startswith("policy_rate"):
        return "Policy-rate path"
    if f in ("is_zlb_era",):
        return "Rate regime"
    if any(k in f for k in ("hhi", "npl", "capital", "sovereign")):
        return "Banking and sovereign"
    return "Market and macro"

def feature_bars():
    fc = pd.read_csv(os.path.join(TAB, "feature_comparison_nfc.csv"))
    sub = fc[(fc.model == "EBM") & (fc.measure == "ebm_global_importance")].copy()
    sub = sub[~sub.feature.str.startswith("country_")]
    sub = sub.sort_values("value", ascending=False).head(9).iloc[::-1]
    labels = [FEAT_LABEL.get(f, f) for f in sub.feature]
    colors = [GCOLOR[sem_group(f)] for f in sub.feature]
    y = np.arange(len(sub))
    fig, ax = plt.subplots(figsize=(8.9, 5.0))
    ax.barh(y, sub.value.values, color=colors, height=0.7, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=13)
    ax.set_xlabel("EBM global importance", fontsize=12.5)
    ax.set_axisbelow(True); ax.xaxis.grid(True, color=GREY300, lw=0.8)
    ax.set_xlim(0, sub.value.max() * 1.10)
    handles = [Patch(facecolor=c, label=g) for g, c in SEM_GROUPS]
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=10.8,
              handlelength=1.1, labelspacing=0.3)
    save(fig, "fig_features_nfc.png")

# =====================================================================
# 5. Regime: action-window RMSE by period (NFC)
# =====================================================================
def regime_bars():
    d = pd.read_csv(os.path.join(TAB, "model_performance_by_period_nfc.csv"))
    periods = [("early_policy_actions_2013_2016", "2013 to 2016\npolicy actions"),
               ("tightening_2022_2023", "2022 to 2023\ntightening"),
               ("easing_2024_2025", "2024 to 2025\neasing")]
    models = [("ZeroChange", GREY400, "ZeroChange (naive benchmark)"),
              ("ElasticNet", RED, "ElasticNet (linear, most accurate)"),
              ("XGBoost", SLATE, "XGBoost (flexible, nonlinear)")]
    x = np.arange(len(periods)); w = 0.26
    fig, ax = plt.subplots(figsize=(8.5, 4.7))
    for i, (m, c, lab) in enumerate(models):
        vals = [d[(d.period == p) & (d.model == m)].action_rmse.iloc[0] for p, _ in periods]
        bars = ax.bar(x + (i - 1) * w, vals, w, color=c, label=lab, zorder=3)
        for b, v in zip(bars, vals):
            ax.text(b.get_x()+b.get_width()/2, v+0.004, f"{v:.2f}",
                    ha="center", va="bottom", fontsize=10, color=INK)
    ax.set_xticks(x); ax.set_xticklabels([l for _, l in periods], fontsize=12.5)
    ax.set_ylabel("Action-window RMSE (pp)", fontsize=12.5)
    ax.set_ylim(0, 0.44)
    ax.set_axisbelow(True); ax.yaxis.grid(True, color=GREY300, lw=0.8)
    ax.legend(loc="upper right", frameon=False, fontsize=11)
    save(fig, "fig_regime_nfc.png")

# =====================================================================
# 6. EBM shape function for the current policy-rate change (NFC)
#    Brand restyle of outputs/figures/ebm_nfc_dpolicy_rate.png
# =====================================================================
def ebm_shape():
    xs = [-0.71, -0.61, -0.46, -0.28, -0.13, -0.05, 0.05, 0.25, 0.50, 0.69]
    ys = [-0.48, -0.28, -0.30, -0.072, -0.048, -0.012, 0.009, 0.028, 0.017, 0.15]
    fig, ax = plt.subplots(figsize=(8.4, 4.9))
    ax.axhline(0, color=GREY500, lw=1.0)
    ax.axvline(0, color=GREY400, lw=1.0, ls=(0, (3, 3)))
    ax.plot(xs, ys, color=RED, lw=2.6, marker="o", markersize=7,
            markerfacecolor=RED, markeredgecolor="white", zorder=3)
    ax.set_xlabel("Policy-rate change in the current month (percentage points)", fontsize=12.5)
    ax.set_ylabel("EBM contribution to the\npredicted corporate-rate change", fontsize=12)
    ax.set_axisbelow(True); ax.yaxis.grid(True, color=GREY300, lw=0.8)
    ax.annotate("A large cut lowers the\nprediction more steeply",
                xy=(-0.66, -0.40), xytext=(-0.30, -0.45),
                fontsize=11.5, color=RED_DARK, va="center",
                arrowprops=dict(arrowstyle="->", color=RED_DARK, lw=1.4))
    save(fig, "fig_ebm_shape.png")

if __name__ == "__main__":
    make_logo()
    country_rates()
    scalar_bars("nfc", "ElasticNet", "fig_scalar_nfc.png")
    scalar_bars("hh", "PolicyLagFE_OLS", "fig_scalar_hh.png")
    joint_bars()
    feature_bars()
    regime_bars()
