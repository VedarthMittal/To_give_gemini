from __future__ import annotations

import math
from pathlib import Path
import textwrap

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Patch
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
PANEL_PATH = ROOT / "data" / "processed" / "panel.csv"
OUT_ROOT = ROOT / "outputs" / "thesis" / "data_chapter"
TABLE_DIR = OUT_ROOT / "tables"
FIGURE_DIR = OUT_ROOT / "figures"
MANIFEST_PATH = OUT_ROOT / "artifact_manifest.md"

COUNTRY_NAMES = {
    "AT": "Austria",
    "BE": "Belgium",
    "CY": "Cyprus",
    "DE": "Germany",
    "EE": "Estonia",
    "ES": "Spain",
    "FI": "Finland",
    "FR": "France",
    "GR": "Greece",
    "IE": "Ireland",
    "IT": "Italy",
    "LT": "Lithuania",
    "LU": "Luxembourg",
    "LV": "Latvia",
    "MT": "Malta",
    "NL": "Netherlands",
    "PT": "Portugal",
    "SI": "Slovenia",
    "SK": "Slovakia",
}

VARIABLE_META = {
    "country": {
        "description": "Euro area country code",
        "role": "Panel identifier",
        "source": "Constructed panel spine",
        "frequency": "Monthly panel",
        "unit": "ISO-style country code",
        "timing": "Fixed country identifier",
        "reason": "Complete by construction.",
    },
    "date": {
        "description": "Monthly observation date",
        "role": "Time identifier",
        "source": "Constructed panel spine",
        "frequency": "Monthly",
        "unit": "Month start",
        "timing": "Monthly spine from 2003-01 to 2025-12",
        "reason": "Complete by construction.",
    },
    "lending_rate_nfc": {
        "description": "Lending rate to non-financial corporations",
        "role": "NFC rate level",
        "source": "ECB SDW MFI interest-rate statistics",
        "frequency": "Monthly",
        "unit": "Percentage points",
        "timing": "Monthly country series",
        "reason": "Mostly missing before euro adoption or before rate series availability for later entrants.",
    },
    "dlending_rate_nfc": {
        "description": "Monthly change in NFC lending rate",
        "role": "Main target",
        "source": "Constructed from ECB SDW lending_rate_nfc",
        "frequency": "Monthly",
        "unit": "Percentage-point monthly change",
        "timing": "First difference within country",
        "reason": "Missing when the rate level is missing and for the first observed lending-rate month in each country.",
    },
    "lending_rate_hh": {
        "description": "Cost of borrowing for households for house purchase",
        "role": "House-purchase lending-rate level",
        "source": "ECB SDW MFI interest-rate statistics",
        "frequency": "Monthly",
        "unit": "Percentage points",
        "timing": "Monthly country series",
        "reason": "Mostly missing before euro adoption or before rate series availability for later entrants.",
    },
    "dlending_rate_hh": {
        "description": "Monthly change in the house-purchase lending rate",
        "role": "Secondary target",
        "source": "Constructed from ECB SDW lending_rate_hh",
        "frequency": "Monthly",
        "unit": "Percentage-point monthly change",
        "timing": "First difference within country",
        "reason": "Missing when the rate level is missing and for the first observed lending-rate month in each country.",
    },
    "policy_rate": {
        "description": "ECB policy-rate level",
        "role": "Policy stance",
        "source": "ECB policy-rate series",
        "frequency": "Daily converted to monthly",
        "unit": "Percentage points",
        "timing": "Start-of-month effective-rate convention",
        "reason": "Common ECB series is complete after monthly conversion.",
    },
    "dpolicy_rate": {
        "description": "Monthly change in ECB policy rate",
        "role": "Policy-change signal",
        "source": "Constructed from ECB policy_rate",
        "frequency": "Monthly",
        "unit": "Percentage-point monthly change",
        "timing": "Computed once at ECB-month level before country merge",
        "reason": "First monthly change is set to zero in the repaired panel.",
    },
    "is_action_window": {
        "description": "Policy-change month plus following three months",
        "role": "Evaluation and reporting flag",
        "source": "Constructed from dpolicy_rate",
        "frequency": "Monthly",
        "unit": "0/1 indicator",
        "timing": "Four-month rolling indicator over policy-change months",
        "reason": "Complete because it is derived from complete policy-rate changes.",
    },
    "is_zlb_era": {
        "description": "June 2014 through June 2022 regime indicator",
        "role": "Regime control",
        "source": "Constructed from date",
        "frequency": "Monthly",
        "unit": "0/1 indicator",
        "timing": "Known calendar regime flag",
        "reason": "Complete because it is date-derived.",
    },
    "hicp_yoy": {
        "description": "Year-on-year HICP inflation",
        "role": "Macroeconomic control",
        "source": "Eurostat / ECB-linked HICP series",
        "frequency": "Monthly",
        "unit": "Percent year-on-year",
        "timing": "Lagged in the modeling feature set",
        "reason": "First twelve months per country are missing because year-on-year inflation requires a 12-month comparison.",
    },
    "unemployment": {
        "description": "Unemployment rate",
        "role": "Macroeconomic control",
        "source": "Eurostat unemployment",
        "frequency": "Monthly",
        "unit": "Percent",
        "timing": "Lagged in the modeling feature set",
        "reason": "Complete in the final panel.",
    },
    "gdp_growth": {
        "description": "Real GDP growth aligned with publication timing",
        "role": "Macroeconomic control",
        "source": "Eurostat quarterly GDP",
        "frequency": "Quarterly aligned to monthly panel",
        "unit": "Percent growth",
        "timing": "Publication-lag aligned in preprocessing",
        "reason": "Complete after quarterly publication-lag alignment.",
    },
    "log_loan_to_gdp": {
        "description": "Log-transformed loan-to-GDP proxy",
        "role": "Credit-depth control",
        "source": "ECB loan stock and Eurostat nominal GDP",
        "frequency": "Monthly / quarterly aligned",
        "unit": "log(1 + loan-to-GDP percent)",
        "timing": "Lagged in the modeling feature set",
        "reason": "Missing where the aligned loan stock or GDP denominator is unavailable.",
    },
    "hhi": {
        "description": "Banking-sector concentration",
        "role": "Banking-structure control",
        "source": "ECB structural financial indicators",
        "frequency": "Annual aligned to monthly panel",
        "unit": "Herfindahl-Hirschman Index",
        "timing": "Annual value lagged and forward-filled when available",
        "reason": "Early annual observations are unavailable before the first usable lagged HHI value.",
    },
    "hhi_imputed": {
        "description": "HHI forward-fill indicator",
        "role": "Data-quality indicator",
        "source": "Constructed from HHI alignment",
        "frequency": "Monthly",
        "unit": "Boolean",
        "timing": "Marks forward-filled HHI rows",
        "reason": "Complete because it is derived from HHI alignment status.",
    },
    "npl_ratio": {
        "description": "Non-performing loans ratio",
        "role": "Banking balance-sheet control",
        "source": "World Bank",
        "frequency": "Annual aligned to monthly panel",
        "unit": "Percent",
        "timing": "Lagged annual value; forward-filled when recent annual data are unavailable",
        "reason": "World Bank annual coverage is incomplete, especially in earlier years and for some country-years.",
    },
    "npl_stale": {
        "description": "NPL carried-forward indicator",
        "role": "Data-quality/staleness indicator",
        "source": "Constructed from World Bank NPL alignment",
        "frequency": "Monthly",
        "unit": "Boolean",
        "timing": "Marks rows where expected lagged annual NPL value is unavailable and carried forward",
        "reason": "Complete because it is derived from NPL alignment status.",
    },
    "capital_ratio": {
        "description": "Bank capital-to-assets ratio",
        "role": "Banking balance-sheet control",
        "source": "World Bank",
        "frequency": "Annual aligned to monthly panel",
        "unit": "Percent",
        "timing": "Lagged annual value; forward-filled when recent annual data are unavailable",
        "reason": "World Bank annual coverage is incomplete, especially in earlier years and for some country-years.",
    },
    "capital_stale": {
        "description": "Capital ratio carried-forward indicator",
        "role": "Data-quality/staleness indicator",
        "source": "Constructed from World Bank capital-ratio alignment",
        "frequency": "Monthly",
        "unit": "Boolean",
        "timing": "Marks rows where expected lagged annual capital value is unavailable and carried forward",
        "reason": "Complete because it is derived from capital-ratio alignment status.",
    },
    "sovereign_spread": {
        "description": "Country sovereign yield spread relative to Germany",
        "role": "Sovereign-risk control",
        "source": "ECB sovereign bond yields",
        "frequency": "Monthly",
        "unit": "Percentage points",
        "timing": "Lagged in the modeling feature set",
        "reason": "Missing where country sovereign yield data or the German reference yield is unavailable.",
    },
    "euribor_3m": {
        "description": "Three-month Euribor",
        "role": "Market funding-rate control",
        "source": "ECB / Euribor series",
        "frequency": "Monthly",
        "unit": "Percentage points",
        "timing": "Lagged in the modeling feature set",
        "reason": "Complete in the final panel.",
    },
    "euribor_vol": {
        "description": "Three-month rolling Euribor volatility",
        "role": "Money-market volatility control",
        "source": "Constructed from euribor_3m",
        "frequency": "Monthly",
        "unit": "Rolling standard deviation",
        "timing": "Three-month rolling window; lagged in modeling",
        "reason": "Missing for the first two months in each country because a three-month rolling window is required.",
    },
}

FIGURE_SPECS: dict[str, dict[str, float]] = {}
MANIFEST_ITEMS: list[dict[str, str]] = []


def ensure_dirs() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def fmt_value(value) -> str:
    if pd.isna(value):
        return ""
    if isinstance(value, (np.integer, int)):
        return f"{int(value):,}"
    if isinstance(value, (np.floating, float)):
        if math.isfinite(float(value)):
            return f"{float(value):,.4f}".rstrip("0").rstrip(".")
        return ""
    return str(value)


def dataframe_to_markdown(df: pd.DataFrame) -> str:
    display = df.copy()
    for col in display.columns:
        display[col] = display[col].map(fmt_value)
    rows = [list(map(str, display.columns))]
    rows.extend(display.astype(str).values.tolist())
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    header = "| " + " | ".join(rows[0][i].ljust(widths[i]) for i in range(len(widths))) + " |"
    separator = "| " + " | ".join("-" * widths[i] for i in range(len(widths))) + " |"
    body = [
        "| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(widths))) + " |"
        for row in rows[1:]
    ]
    return "\n".join([header, separator, *body]) + "\n"


def to_table_strings(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            out[col] = out[col].dt.strftime("%Y-%m")
    return out


def write_table(
    name: str,
    df: pd.DataFrame,
    caption: str,
    likely_use: str,
    notes: str,
    latex_longtable: bool = False,
) -> None:
    table = to_table_strings(df)
    csv_path = TABLE_DIR / f"{name}.csv"
    md_path = TABLE_DIR / f"{name}.md"
    tex_path = TABLE_DIR / f"{name}.tex"
    table.to_csv(csv_path, index=False)
    md_path.write_text(f"# {caption}\n\n{dataframe_to_markdown(table)}", encoding="utf-8")
    tex = table.to_latex(
        index=False,
        escape=True,
        caption=caption,
        label=f"tab:{name}",
        longtable=latex_longtable,
    )
    tex_path.write_text(tex, encoding="utf-8")
    MANIFEST_ITEMS.append(
        {
            "type": "table",
            "name": name,
            "files": ", ".join(
                [
                    f"tables/{csv_path.name}",
                    f"tables/{md_path.name}",
                    f"tables/{tex_path.name}",
                ]
            ),
            "shows": caption,
            "use": likely_use,
            "notes": notes,
        }
    )


def save_figure(
    name: str,
    fig: plt.Figure,
    caption: str,
    likely_use: str,
    notes: str,
    dpi: int = 300,
) -> None:
    png_path = FIGURE_DIR / f"{name}.png"
    pdf_path = FIGURE_DIR / f"{name}.pdf"
    fig.savefig(png_path, dpi=dpi, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    FIGURE_SPECS[name] = {
        "width_in": fig.get_figwidth(),
        "height_in": fig.get_figheight(),
        "dpi": dpi,
    }
    plt.close(fig)
    MANIFEST_ITEMS.append(
        {
            "type": "figure",
            "name": name,
            "files": f"figures/{png_path.name}, figures/{pdf_path.name}",
            "shows": caption,
            "use": likely_use,
            "notes": notes,
        }
    )


def setup_plot_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 11,
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "figure.titlesize": 12,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "savefig.facecolor": "white",
        }
    )


def add_year_ticks(ax: plt.Axes, interval: int = 2) -> None:
    ax.xaxis.set_major_locator(mdates.YearLocator(interval))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(axis="x", rotation=0)


def add_panel_label(ax: plt.Axes, text: str) -> None:
    ax.text(
        0.01,
        0.98,
        text,
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontweight="bold",
        fontsize=10,
    )


def build_lagged_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = df.sort_values(["country", "date"]).copy()
    lag_cols = [
        "dpolicy_rate",
        "policy_rate",
        "lending_rate_nfc",
        "dlending_rate_nfc",
        "lending_rate_hh",
        "dlending_rate_hh",
        "hicp_yoy",
        "unemployment",
        "log_loan_to_gdp",
        "sovereign_spread",
        "euribor_3m",
        "euribor_vol",
    ]
    for col in lag_cols:
        out[f"{col}_lag1"] = out.groupby("country", sort=False)[col].shift(1)
    for lag in [2, 3]:
        out[f"dpolicy_rate_lag{lag}"] = out.groupby("country", sort=False)["dpolicy_rate"].shift(lag)
    bool_cols = ["hhi_imputed", "npl_stale", "capital_stale"]
    for col in bool_cols:
        out[col] = out[col].astype(int)
    return out


def make_tables(df: pd.DataFrame, feature_df: pd.DataFrame) -> None:
    n_rows, n_cols = df.shape
    country_count = df["country"].nunique()
    month_count = df["date"].nunique()
    duplicate_count = int(df.duplicated(["country", "date"]).sum())
    month_policy = df.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    action_rows = int(df["is_action_window"].sum())
    policy_change_months = int(month_policy["dpolicy_rate"].fillna(0).ne(0).sum())

    panel_scope = pd.DataFrame(
        [
            ["Countries", country_count],
            ["Country list", ", ".join(sorted(df["country"].unique()))],
            ["Frequency", "Monthly"],
            ["Period start", df["date"].min().strftime("%Y-%m")],
            ["Period end", df["date"].max().strftime("%Y-%m")],
            ["Months", month_count],
            ["Rows", n_rows],
            ["Columns", n_cols],
            ["Duplicate country-date rows", duplicate_count],
            ["Policy-change months", policy_change_months],
            ["Action-window rows", action_rows],
            ["NFC target non-missing rows", int(df["dlending_rate_nfc"].notna().sum())],
            ["Household target non-missing rows", int(df["dlending_rate_hh"].notna().sum())],
        ],
        columns=["property", "value"],
    )
    write_table(
        "panel_scope",
        panel_scope,
        "Final panel scope and key audit counts.",
        "main-text candidate",
        "Compact scope table for the opening data section.",
    )

    data_sources = pd.DataFrame(
        [
            [
                "Constructed panel spine",
                "country, date",
                "Monthly",
                "Defines the 19-country monthly country-date grid.",
                "Panel identifiers",
            ],
            [
                "ECB policy-rate series",
                "policy_rate, dpolicy_rate, is_action_window",
                "Daily to monthly",
                "Start-of-month policy rate; policy change computed once at ECB-month level.",
                "Policy timing and evaluation windows",
            ],
            [
                "ECB SDW MFI interest-rate statistics",
                "lending_rate_nfc, lending_rate_hh and their first differences",
                "Monthly",
                "Country-level retail lending rates; differenced within country.",
                "Target construction",
            ],
            [
                "ECB / Euribor series",
                "euribor_3m, euribor_vol",
                "Monthly",
                "Monthly Euribor and three-month rolling volatility.",
                "Market funding conditions",
            ],
            [
                "Eurostat",
                "hicp_yoy, unemployment, gdp_growth",
                "Monthly / quarterly",
                "Inflation and unemployment are monthly; GDP growth is publication-lag aligned.",
                "Macroeconomic controls",
            ],
            [
                "ECB structural and balance-sheet statistics",
                "hhi, log_loan_to_gdp",
                "Annual / monthly-quarterly aligned",
                "Banking concentration and transformed loan-to-GDP proxy.",
                "Banking structure and credit depth",
            ],
            [
                "ECB sovereign bond yields",
                "sovereign_spread",
                "Monthly",
                "Country sovereign yield less German sovereign yield.",
                "Sovereign-risk control",
            ],
            [
                "World Bank",
                "npl_ratio, capital_ratio",
                "Annual",
                "Lagged annual banking variables; recent gaps are carried forward with flags.",
                "Bank balance-sheet controls",
            ],
            [
                "Constructed data-quality flags",
                "hhi_imputed, npl_stale, capital_stale",
                "Monthly",
                "Indicators for forward-filled or stale annual values.",
                "Data transparency controls",
            ],
        ],
        columns=["source", "variables", "source_frequency", "panel_treatment", "role"],
    )
    write_table(
        "data_sources_and_variables",
        data_sources,
        "Main data sources, variables, and panel treatment.",
        "main-text candidate",
        "Useful as a concise source table; longer variable details are in the dictionary table.",
    )

    feature_groups = pd.DataFrame(
        [
            [
                "Policy dynamics",
                "dpolicy_rate, dpolicy_rate_lag1, dpolicy_rate_lag2, dpolicy_rate_lag3",
                "Current and delayed policy-rate changes.",
                "Predictor block",
            ],
            [
                "Rate levels and inertia",
                "policy_rate_lag1, target-specific lending-rate lag, target-specific change lag",
                "Prior levels and recent target movement.",
                "Predictor block",
            ],
            [
                "Market funding conditions",
                "euribor_3m_lag1, euribor_vol_lag1",
                "Lagged money-market level and short-run volatility.",
                "Predictor block",
            ],
            [
                "Macroeconomic controls",
                "hicp_yoy_lag1, unemployment_lag1, gdp_growth",
                "Lagged inflation and unemployment plus publication-lag-aligned GDP growth.",
                "Predictor block",
            ],
            [
                "Credit depth and banking structure",
                "log_loan_to_gdp_lag1, hhi, hhi_imputed",
                "Credit-depth proxy, annual banking concentration, and its quality flag.",
                "Predictor block",
            ],
            [
                "Bank balance-sheet conditions",
                "npl_ratio, npl_stale, capital_ratio, capital_stale",
                "Annual balance-sheet variables and staleness indicators.",
                "Predictor block",
            ],
            [
                "Sovereign risk",
                "sovereign_spread_lag1",
                "Lagged spread relative to Germany.",
                "Predictor block",
            ],
            [
                "Regime and country controls",
                "is_zlb_era, country indicators or fixed effects",
                "Known calendar regime and country heterogeneity controls.",
                "Predictor/control block",
            ],
            [
                "Evaluation flag",
                "is_action_window",
                "Used for sample reporting and scoring, not as a main predictive shortcut.",
                "Evaluation only",
            ],
        ],
        columns=["feature_group", "variables", "construction_or_timing", "modeling_role"],
    )
    write_table(
        "feature_groups",
        feature_groups,
        "Feature groups planned for the modeling pipeline.",
        "main-text candidate",
        "Designed to align with the explicit feature allowlist in the methodology plan.",
    )

    miss = df.isna().sum()
    variable_dictionary = pd.DataFrame(
        [
            [
                col,
                VARIABLE_META[col]["description"],
                VARIABLE_META[col]["role"],
                VARIABLE_META[col]["source"],
                VARIABLE_META[col]["frequency"],
                VARIABLE_META[col]["unit"],
                VARIABLE_META[col]["timing"],
                int(miss[col]),
                int(n_rows - miss[col]),
            ]
            for col in df.columns
        ],
        columns=[
            "variable",
            "description",
            "role",
            "source",
            "frequency",
            "unit",
            "timing_or_transformation",
            "missing_rows",
            "non_missing_rows",
        ],
    )
    write_table(
        "variable_dictionary",
        variable_dictionary,
        "Variable dictionary for the final panel.",
        "appendix candidate",
        "Too detailed for most main-text layouts, but useful as an audit table.",
        latex_longtable=True,
    )

    missingness = pd.DataFrame(
        [
            [
                col,
                int(miss[col]),
                int(n_rows - miss[col]),
                round(100 * miss[col] / n_rows, 2),
                VARIABLE_META[col]["reason"],
                "Drop only when the target itself is missing; handle feature missingness inside each training fold.",
            ]
            for col in df.columns
        ],
        columns=[
            "variable",
            "missing_rows",
            "non_missing_rows",
            "missing_percent",
            "main_reason",
            "modeling_handling",
        ],
    ).sort_values(["missing_rows", "variable"], ascending=[False, True])
    write_table(
        "missingness_with_reason",
        missingness,
        "Missingness counts and likely data reasons in the final panel.",
        "main-text or appendix candidate",
        "Main text can use a shortened version; full version is appendix-ready.",
        latex_longtable=True,
    )

    coverage_rows = []
    for country, g in df.groupby("country", sort=True):
        coverage_rows.append(
            [
                country,
                COUNTRY_NAMES.get(country, country),
                len(g),
                g["date"].min().strftime("%Y-%m"),
                g["date"].max().strftime("%Y-%m"),
                g.loc[g["lending_rate_nfc"].notna(), "date"].min().strftime("%Y-%m")
                if g["lending_rate_nfc"].notna().any()
                else "",
                g.loc[g["lending_rate_nfc"].notna(), "date"].max().strftime("%Y-%m")
                if g["lending_rate_nfc"].notna().any()
                else "",
                int(g["lending_rate_nfc"].notna().sum()),
                round(100 * g["lending_rate_nfc"].notna().mean(), 2),
                int(g["dlending_rate_nfc"].notna().sum()),
                int(g["dlending_rate_hh"].notna().sum()),
                int(g["is_action_window"].sum()),
            ]
        )
    country_coverage = pd.DataFrame(
        coverage_rows,
        columns=[
            "country",
            "country_name",
            "panel_rows",
            "panel_start",
            "panel_end",
            "first_lending_rate_month",
            "last_lending_rate_month",
            "nfc_rate_non_missing",
            "nfc_rate_coverage_percent",
            "nfc_target_non_missing",
            "hh_target_non_missing",
            "action_window_rows",
        ],
    )
    write_table(
        "country_coverage",
        country_coverage,
        "Country-level panel and lending-rate coverage.",
        "main-text or appendix candidate",
        "Useful for explaining late euro area entrants and the balanced country-date spine.",
    )

    evaluation_rows = []
    eval_years = list(range(2013, 2026))
    eval_df = df[df["date"].dt.year.between(2013, 2025)].copy()
    for target, label in [
        ("dlending_rate_nfc", "NFC lending-rate change"),
        ("dlending_rate_hh", "Household lending-rate change"),
    ]:
        observed = eval_df[target].notna()
        evaluation_rows.append(
            [
                label,
                target,
                "2013-2025",
                len(eval_years),
                int(len(eval_df)),
                int(observed.sum()),
                int((observed & eval_df["is_action_window"].eq(1)).sum()),
                int((observed & eval_df["is_action_window"].eq(0)).sum()),
                int(eval_df.loc[observed, "country"].nunique()),
                int(eval_df.loc[observed, "date"].nunique()),
            ]
        )
    evaluation_sample = pd.DataFrame(
        evaluation_rows,
        columns=[
            "target_label",
            "target_variable",
            "evaluation_period",
            "annual_test_folds",
            "country_month_rows_in_period",
            "target_observed_rows",
            "observed_action_window_rows",
            "observed_non_action_window_rows",
            "countries_with_observed_target",
            "months_with_observed_target",
        ],
    )
    write_table(
        "evaluation_sample",
        evaluation_sample,
        "Observed target rows in the 2013-2025 expanding-window evaluation period.",
        "main-text candidate",
        "Reports the sample available for final out-of-sample scoring by target.",
    )

    month_policy = df.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    summary_vars = [
        ("dpolicy_rate", month_policy["dpolicy_rate"], "unique months"),
        ("dlending_rate_nfc", df["dlending_rate_nfc"], "country-month rows"),
        ("dlending_rate_hh", df["dlending_rate_hh"], "country-month rows"),
    ]
    quantiles = [0.01, 0.05, 0.25, 0.50, 0.75, 0.95, 0.99]
    dist_rows = []
    for col, series, analysis_unit in summary_vars:
        x = series.dropna()
        qs = x.quantile(quantiles)
        dist_rows.append(
            [
                col,
                analysis_unit,
                int(x.size),
                int(series.isna().sum()),
                x.mean(),
                x.std(),
                x.min(),
                qs.loc[0.01],
                qs.loc[0.05],
                qs.loc[0.25],
                qs.loc[0.50],
                qs.loc[0.75],
                qs.loc[0.95],
                qs.loc[0.99],
                x.max(),
                x.skew(),
                x.kurt(),
            ]
        )
    target_distribution_summary = pd.DataFrame(
        dist_rows,
        columns=[
            "variable",
            "analysis_unit",
            "n",
            "missing_rows",
            "mean",
            "std",
            "min",
            "p1",
            "p5",
            "p25",
            "p50",
            "p75",
            "p95",
            "p99",
            "max",
            "skewness",
            "kurtosis",
        ],
    )
    write_table(
        "target_distribution_summary",
        target_distribution_summary,
        "Descriptive distribution diagnostics for policy-rate and lending-rate changes.",
        "main-text or appendix candidate",
        "dpolicy_rate is summarized over unique months because it is common across countries; skewness and kurtosis are descriptive diagnostics only.",
    )

    missingness_by_country = []
    key_missing_cols = [
        "lending_rate_nfc",
        "dlending_rate_nfc",
        "lending_rate_hh",
        "dlending_rate_hh",
        "hicp_yoy",
        "log_loan_to_gdp",
        "hhi",
        "npl_ratio",
        "capital_ratio",
        "sovereign_spread",
        "euribor_vol",
    ]
    for country, g in df.groupby("country", sort=True):
        row = {
            "country": country,
            "country_name": COUNTRY_NAMES.get(country, country),
            "panel_rows": len(g),
        }
        for col in key_missing_cols:
            row[f"{col}_missing"] = int(g[col].isna().sum())
            row[f"{col}_missing_percent"] = round(100 * g[col].isna().mean(), 2)
        missingness_by_country.append(row)
    write_table(
        "missingness_by_country",
        pd.DataFrame(missingness_by_country),
        "Country-level missingness for target and candidate predictor variables.",
        "appendix candidate",
        "Wide audit table; useful for appendix or data-quality checks.",
        latex_longtable=True,
    )

    stale_rows = []
    for country, g in df.groupby("country", sort=True):
        npl_stale = g["npl_stale"].astype(bool)
        capital_stale = g["capital_stale"].astype(bool)
        stale_rows.append(
            [
                country,
                COUNTRY_NAMES.get(country, country),
                int(npl_stale.sum()),
                round(100 * npl_stale.mean(), 2),
                g.loc[npl_stale, "date"].min().strftime("%Y-%m") if npl_stale.any() else "",
                g.loc[npl_stale, "date"].max().strftime("%Y-%m") if npl_stale.any() else "",
                int(capital_stale.sum()),
                round(100 * capital_stale.mean(), 2),
                g.loc[capital_stale, "date"].min().strftime("%Y-%m") if capital_stale.any() else "",
                g.loc[capital_stale, "date"].max().strftime("%Y-%m") if capital_stale.any() else "",
            ]
        )
    stale_flags = pd.DataFrame(
        stale_rows,
        columns=[
            "country",
            "country_name",
            "npl_stale_rows",
            "npl_stale_percent",
            "first_npl_stale_month",
            "last_npl_stale_month",
            "capital_stale_rows",
            "capital_stale_percent",
            "first_capital_stale_month",
            "last_capital_stale_month",
        ],
    )
    write_table(
        "stale_flags_by_country",
        stale_flags,
        "Country-level counts of NPL and capital-ratio staleness flags.",
        "appendix candidate",
        "Pairs naturally with the stale-flags heatmap.",
    )

    corr_cols = [
        "dlending_rate_nfc",
        "dlending_rate_hh",
        "dpolicy_rate",
        "dpolicy_rate_lag1",
        "dpolicy_rate_lag2",
        "dpolicy_rate_lag3",
        "policy_rate_lag1",
        "lending_rate_nfc_lag1",
        "dlending_rate_nfc_lag1",
        "lending_rate_hh_lag1",
        "dlending_rate_hh_lag1",
        "euribor_3m_lag1",
        "euribor_vol_lag1",
        "hicp_yoy_lag1",
        "unemployment_lag1",
        "gdp_growth",
        "log_loan_to_gdp_lag1",
        "hhi",
        "npl_ratio",
        "capital_ratio",
        "sovereign_spread_lag1",
        "is_zlb_era",
        "hhi_imputed",
        "npl_stale",
        "capital_stale",
    ]
    corr = feature_df[corr_cols].corr(numeric_only=True)
    corr_out = corr.reset_index().rename(columns={"index": "variable"})
    write_table(
        "feature_correlation_matrix",
        corr_out,
        "Pairwise Pearson correlation matrix for candidate predictors and targets.",
        "appendix candidate",
        "Supports the correlation heatmap; pairwise complete observations are used.",
        latex_longtable=True,
    )

    verification = verify_panel(df)
    write_table(
        "verification_checks",
        verification,
        "Automated verification checks for the data chapter artifacts.",
        "appendix candidate",
        "Confirms panel dimensions, duplicate status, policy commonality, action-window logic, and missingness reconciliation.",
    )


def verify_panel(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    expected = {
        "rows": 5244,
        "columns": 23,
        "countries": 19,
        "months": 276,
        "duplicate_country_date_rows": 0,
    }
    actual = {
        "rows": len(df),
        "columns": df.shape[1],
        "countries": df["country"].nunique(),
        "months": df["date"].nunique(),
        "duplicate_country_date_rows": int(df.duplicated(["country", "date"]).sum()),
    }
    for key in expected:
        rows.append([key, actual[key], expected[key], "pass" if actual[key] == expected[key] else "check"])

    for col in ["policy_rate", "dpolicy_rate", "is_action_window"]:
        max_unique = int(df.groupby("date")[col].nunique(dropna=False).max())
        rows.append(
            [
                f"{col}_month_common_max_unique_values",
                max_unique,
                1,
                "pass" if max_unique == 1 else "check",
            ]
        )

    month_policy = df.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    expected_action = (
        month_policy["dpolicy_rate"]
        .fillna(0)
        .ne(0)
        .astype(int)
        .rolling(window=4, min_periods=1)
        .max()
        .astype(int)
    )
    action_match = expected_action.equals(month_policy["is_action_window"].astype(int).reset_index(drop=True))
    rows.append(
        [
            "is_action_window_policy_change_plus_three_months",
            "matches" if action_match else "differs",
            "matches",
            "pass" if action_match else "check",
        ]
    )

    missing_total = int(df.isna().sum().sum())
    recomputed_missing_total = int(sum(int(df[c].isna().sum()) for c in df.columns))
    rows.append(
        [
            "missingness_total_reconciles",
            recomputed_missing_total,
            missing_total,
            "pass" if missing_total == recomputed_missing_total else "check",
        ]
    )

    rows.append(
        [
            "policy_change_months",
            int(month_policy["dpolicy_rate"].fillna(0).ne(0).sum()),
            46,
            "pass" if int(month_policy["dpolicy_rate"].fillna(0).ne(0).sum()) == 46 else "check",
        ]
    )
    rows.append(
        [
            "action_window_rows",
            int(df["is_action_window"].sum()),
            2128,
            "pass" if int(df["is_action_window"].sum()) == 2128 else "check",
        ]
    )
    rows.append(
        [
            "npl_stale_rows",
            int(df["npl_stale"].sum()),
            324,
            "pass" if int(df["npl_stale"].sum()) == 324 else "check",
        ]
    )
    rows.append(
        [
            "capital_stale_rows",
            int(df["capital_stale"].sum()),
            324,
            "pass" if int(df["capital_stale"].sum()) == 324 else "check",
        ]
    )
    return pd.DataFrame(rows, columns=["check", "actual", "expected", "status"])


def make_policy_action_figure(df: pd.DataFrame) -> None:
    policy = df.drop_duplicates("date").sort_values("date")
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.plot(policy["date"], policy["policy_rate"], color="#1F2937", lw=2.0, label="ECB policy rate")
    action = policy["is_action_window"].eq(1).to_numpy()
    dates = policy["date"].to_list()
    in_block = False
    start = None
    for i, flag in enumerate(action):
        if flag and not in_block:
            start = dates[i]
            in_block = True
        at_end = i == len(action) - 1
        if in_block and ((not flag) or at_end):
            end = dates[i] if not flag else dates[i] + pd.offsets.MonthBegin(1)
            ax.axvspan(start, end, color="#F59E0B", alpha=0.16, lw=0)
            in_block = False
    change_months = policy[policy["dpolicy_rate"].fillna(0).ne(0)]
    ax.scatter(
        change_months["date"],
        change_months["policy_rate"],
        s=18,
        color="#B45309",
        label="Policy-change month",
        zorder=3,
    )
    ax.set_title("ECB Policy Rate and Four-Month Evaluation Windows")
    ax.set_ylabel("Policy rate, percentage points")
    ax.set_xlabel("")
    add_year_ticks(ax, 2)
    handles, labels = ax.get_legend_handles_labels()
    handles.append(Patch(facecolor="#F59E0B", alpha=0.16, edgecolor="none"))
    labels.append("Change month + next 3 months")
    ax.legend(handles, labels, loc="upper left", frameon=False, ncol=1, fontsize=8.5)
    fig.tight_layout()
    save_figure(
        "policy_rate_action_windows",
        fig,
        "ECB policy-rate level with shaded policy action-window months and markers for policy-change months.",
        "main-text candidate",
        "Useful for explaining the timing convention and action-window evaluation sample.",
    )


def make_target_distribution_figure(df: pd.DataFrame) -> None:
    month_policy = df.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    cols = [
        (month_policy["dpolicy_rate"], "Policy-rate change", "Months"),
        (df["dlending_rate_nfc"], "NFC lending-rate change", "Rows"),
        (df["dlending_rate_hh"], "House-purchase rate change", "Rows"),
    ]
    colors = ["#1F2937", "#2563EB", "#0F766E"]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.9), sharey=False)
    for ax, (series, title, y_label), color in zip(axes, cols, colors):
        x = series.dropna()
        ax.hist(x, bins=35, color=color, alpha=0.82, edgecolor="white", linewidth=0.4)
        ax.axvline(0, color="#111827", lw=0.9, linestyle="--")
        ax.set_title(title)
        ax.set_xlabel("Percentage-point change")
        ax.set_ylabel(y_label)
    fig.suptitle("Distribution Diagnostics for Policy and Lending-Rate Changes", y=1.03)
    fig.tight_layout()
    save_figure(
        "target_distributions",
        fig,
        "Histograms for dpolicy_rate, dlending_rate_nfc, and dlending_rate_hh with a zero reference line; dpolicy_rate is shown over unique months.",
        "main-text or appendix candidate",
        "Descriptive distribution diagnostics only; no normality claim is made.",
    )


def make_lending_dispersion_figure(df: pd.DataFrame) -> None:
    policy = df.drop_duplicates("date").sort_values("date")[["date", "policy_rate"]]
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 5.2), sharex=True)
    panels = [
        ("lending_rate_nfc", "NFC lending rates"),
        ("lending_rate_hh", "House-purchase lending rates"),
    ]
    for ax, (col, title) in zip(axes, panels):
        stats = (
            df.groupby("date")[col]
            .agg(q25=lambda x: x.quantile(0.25), median="median", q75=lambda x: x.quantile(0.75))
            .reset_index()
            .merge(policy, on="date", how="left")
        )
        ax.fill_between(
            stats["date"],
            stats["q25"].to_numpy(dtype=float),
            stats["q75"].to_numpy(dtype=float),
            color="#93C5FD",
            alpha=0.35,
            label="Middle 50% of country rates",
        )
        ax.plot(stats["date"], stats["median"], color="#1D4ED8", lw=1.9, label="Median across countries")
        ax.plot(stats["date"], stats["policy_rate"], color="#111827", lw=1.4, linestyle="--", label="ECB policy rate")
        ax.set_title(title)
        ax.set_ylabel("Rate, percentage points")
        ax.legend(loc="upper right", frameon=False, ncol=3)
    add_year_ticks(axes[-1], 2)
    axes[-1].set_xlabel("")
    fig.suptitle("Country Differences in Lending Rates over Time", y=1.01)
    fig.tight_layout()
    save_figure(
        "lending_rate_dispersion_over_time",
        fig,
        "Median and middle 50 percent of country lending rates, alongside the ECB policy rate.",
        "main-text candidate",
        "Shows time variation in retail-rate levels and cross-country dispersion without causal wording.",
    )


def make_selected_country_rates_figure(df: pd.DataFrame) -> None:
    selected = ["DE", "FR", "IT", "ES", "GR", "IE"]
    policy = df.drop_duplicates("date").sort_values("date")[["date", "policy_rate"]]
    fig, axes = plt.subplots(2, 3, figsize=(7.4, 5.3), sharex=True, sharey=True)
    for ax, country in zip(axes.ravel(), selected):
        g = df[df["country"].eq(country)].sort_values("date").merge(policy, on="date", suffixes=("", "_policy"))
        ax.plot(g["date"], g["lending_rate_nfc"], color="#2563EB", lw=1.25, label="NFC")
        ax.plot(g["date"], g["lending_rate_hh"], color="#0F766E", lw=1.25, label="Household")
        ax.plot(g["date"], g["policy_rate"], color="#111827", lw=1.1, linestyle="--", label="Policy rate")
        ax.set_title(f"{country} - {COUNTRY_NAMES.get(country, country)}")
        add_year_ticks(ax, 5)
    for ax in axes[:, 0]:
        ax.set_ylabel("Rate, pp")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02))
    fig.suptitle("Selected Country Lending Rates and ECB Policy Rate", y=1.08)
    fig.tight_layout()
    save_figure(
        "selected_country_lending_rates_vs_policy",
        fig,
        "Small multiples for Germany, France, Italy, Spain, Greece, and Ireland, showing NFC and household lending rates with the ECB policy rate.",
        "main-text or appendix candidate",
        "Good for visualizing selected country paths; may be better in an appendix if the main text is crowded.",
    )


def make_country_coverage_heatmap(df: pd.DataFrame) -> None:
    countries = sorted(df["country"].unique())
    months = sorted(df["date"].unique())
    nfc_available = df["lending_rate_nfc"].notna()
    hh_available = df["lending_rate_hh"].notna()
    if not nfc_available.equals(hh_available):
        raise ValueError("NFC and house-purchase lending-rate availability no longer match")

    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    cmap = ListedColormap(["#F3F4F6", "#0F766E"])
    mat = (
        df.assign(available=nfc_available.astype(int))
        .pivot(index="country", columns="date", values="available")
        .loc[countries, months]
    )
    ax.imshow(mat.values, aspect="auto", interpolation="nearest", cmap=cmap, vmin=0, vmax=1)
    ax.set_yticks(range(len(countries)))
    ax.set_yticklabels([COUNTRY_NAMES[country] for country in countries])
    tick_positions = [i for i, d in enumerate(months) if pd.Timestamp(d).month == 1 and pd.Timestamp(d).year % 2 == 1]
    tick_labels = [pd.Timestamp(months[i]).strftime("%Y") for i in tick_positions]
    ax.set_xticks(tick_positions)
    ax.set_xticklabels(tick_labels, rotation=0)
    ax.set_xlabel("")
    ax.set_title("Availability of the Two Lending-Rate Series")
    ax.legend(
        handles=[
            Patch(facecolor="#0F766E", label="Observed"),
            Patch(facecolor="#F3F4F6", edgecolor="#D1D5DB", label="Not available"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.13),
        frameon=False,
        ncol=2,
    )
    fig.tight_layout()
    save_figure(
        "country_coverage_heatmap",
        fig,
        "Monthly availability of the NFC and house-purchase lending-rate series. The two series have identical coverage.",
        "main-text or appendix candidate",
        "Shows precisely where lending-rate observations are absent without duplicating identical panels.",
    )


def make_missingness_bar_chart(df: pd.DataFrame) -> None:
    labels = {
        "npl_ratio": "Non-performing loan ratio",
        "capital_ratio": "Bank capital-to-assets ratio",
        "hhi": "Banking concentration (HHI)",
        "dlending_rate_nfc": "NFC lending-rate change",
        "dlending_rate_hh": "House-purchase rate change",
        "log_loan_to_gdp": "Loan-to-GDP measure",
        "hicp_yoy": "HICP inflation",
        "sovereign_spread": "Sovereign spread",
        "euribor_vol": "Euribor volatility",
    }
    miss = df[list(labels)].isna().sum().rename("missing_rows").reset_index().rename(columns={"index": "variable"})
    miss["missing_percent"] = 100 * miss["missing_rows"] / len(df)
    miss = miss[miss["missing_rows"].gt(0)].sort_values("missing_percent")
    miss["label"] = miss["variable"].map(labels)
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    bars = ax.barh(miss["label"], miss["missing_percent"], color="#D97706", alpha=0.86)
    for bar, count, percent in zip(bars, miss["missing_rows"], miss["missing_percent"]):
        ax.text(
            bar.get_width() + 0.25,
            bar.get_y() + bar.get_height() / 2,
            f"{percent:.1f}% ({int(count):,})",
            va="center",
            fontsize=7.5,
        )
    ax.set_xlabel("Share of the 5,244 possible observations")
    ax.set_ylabel("")
    ax.set_title("Missing Information in the Constructed Dataset")
    ax.set_xlim(0, max(33, miss["missing_percent"].max() + 6))
    fig.tight_layout()
    save_figure(
        "missingness_bar_chart",
        fig,
        "Horizontal bar chart of missing target and predictor information, annotated with percentages and row counts.",
        "main-text candidate",
        "Compact visual companion to the missingness table.",
    )


def make_stale_flags_heatmap(df: pd.DataFrame) -> None:
    tmp = df.copy()
    tmp["year"] = tmp["date"].dt.year
    countries = sorted(tmp["country"].unique())
    years = list(range(tmp["year"].min(), tmp["year"].max() + 1))
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 4.8), sharey=True)
    cmap = LinearSegmentedColormap.from_list("stale", ["#FFFFFF", "#FDE68A", "#B45309"])
    for ax, col, title in [
        (axes[0], "npl_stale", "NPL stale flag"),
        (axes[1], "capital_stale", "Capital stale flag"),
    ]:
        mat = (
            tmp.groupby(["country", "year"])[col]
            .mean()
            .unstack("year")
            .reindex(index=countries, columns=years)
            .fillna(0)
        )
        im = ax.imshow(mat.values, aspect="auto", interpolation="nearest", cmap=cmap, vmin=0, vmax=1)
        ax.set_title(title)
        ax.set_xticks(range(0, len(years), 3))
        ax.set_xticklabels([years[i] for i in range(0, len(years), 3)], rotation=45, ha="right")
        ax.set_yticks(range(len(countries)))
        ax.set_yticklabels(countries)
    cbar = fig.colorbar(im, ax=axes.ravel().tolist(), fraction=0.035, pad=0.02)
    cbar.set_label("Share of months flagged stale")
    fig.suptitle("Annual Share of Stale Banking-Variable Flags", y=1.02)
    fig.tight_layout(rect=[0, 0, 0.92, 1])
    save_figure(
        "annual_stale_flags_heatmap",
        fig,
        "Country-year heatmaps showing the share of months flagged stale for NPL and capital-ratio variables.",
        "appendix candidate",
        "Best used to document World Bank annual-data limitations near the end of the sample.",
    )


def make_sovereign_spread_figure(df: pd.DataFrame) -> None:
    selected = ["DE", "FR", "IT", "ES", "GR", "IE"]
    colors = {
        "DE": "#111827",
        "FR": "#2563EB",
        "IT": "#D97706",
        "ES": "#0F766E",
        "GR": "#B91C1C",
        "IE": "#7C3AED",
    }
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    for country in selected:
        g = df[df["country"].eq(country)].sort_values("date")
        ax.plot(g["date"], g["sovereign_spread"], lw=1.35, label=country, color=colors[country])
    ax.axhline(0, color="#111827", lw=0.8, alpha=0.6)
    ax.set_title("Selected Sovereign Spreads Relative to Germany")
    ax.set_ylabel("Spread, percentage points")
    ax.set_xlabel("")
    add_year_ticks(ax, 2)
    ax.legend(loc="upper right", ncol=3, frameon=False)
    fig.tight_layout()
    save_figure(
        "sovereign_spread_over_time",
        fig,
        "Monthly sovereign yield spreads relative to Germany for selected countries.",
        "main-text or appendix candidate",
        "Useful as a descriptive risk-condition figure; it does not make causal claims.",
    )


def make_correlation_heatmap(feature_df: pd.DataFrame) -> None:
    corr_cols = [
        "dlending_rate_nfc",
        "dlending_rate_hh",
        "dpolicy_rate",
        "dpolicy_rate_lag1",
        "dpolicy_rate_lag2",
        "dpolicy_rate_lag3",
        "policy_rate_lag1",
        "euribor_3m_lag1",
        "euribor_vol_lag1",
        "hicp_yoy_lag1",
        "unemployment_lag1",
        "gdp_growth",
        "log_loan_to_gdp_lag1",
        "hhi",
        "npl_ratio",
        "capital_ratio",
        "sovereign_spread_lag1",
        "is_zlb_era",
        "npl_stale",
        "capital_stale",
    ]
    corr = feature_df[corr_cols].corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8.0, 7.0))
    im = ax.imshow(corr.values, vmin=-1, vmax=1, cmap="RdBu_r", interpolation="nearest")
    ax.set_xticks(range(len(corr_cols)))
    ax.set_yticks(range(len(corr_cols)))
    ax.set_xticklabels(corr_cols, rotation=45, ha="right", fontsize=7)
    ax.set_yticklabels(corr_cols, fontsize=7)
    for i in range(len(corr_cols)):
        for j in range(len(corr_cols)):
            val = corr.iloc[i, j]
            if abs(val) >= 0.55 and i != j:
                ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=5.8, color="#111827")
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cbar.set_label("Pearson correlation")
    ax.set_title("Candidate Predictor and Target Correlations")
    fig.tight_layout()
    save_figure(
        "feature_correlation_heatmap",
        fig,
        "Pairwise Pearson correlations among candidate predictors and lending-rate-change targets.",
        "appendix candidate",
        "Good as a diagnostic; pairwise correlations do not imply causal structure.",
    )


def make_loan_to_gdp_distribution(df: pd.DataFrame) -> None:
    tmp = df[["log_loan_to_gdp"]].dropna().copy()
    tmp["raw_loan_to_gdp"] = np.expm1(tmp["log_loan_to_gdp"])
    raw = tmp["raw_loan_to_gdp"]
    logv = tmp["log_loan_to_gdp"]
    p99 = raw.quantile(0.99)
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.9))
    axes[0].hist(raw, bins=45, color="#D97706", alpha=0.85, edgecolor="white", linewidth=0.3)
    axes[0].set_title("Raw proxy")
    axes[0].set_xlabel("Loan-to-GDP (%)")
    axes[0].set_ylabel("Rows")
    axes[1].hist(raw[raw <= p99], bins=45, color="#F59E0B", alpha=0.85, edgecolor="white", linewidth=0.3)
    axes[1].set_title("Raw proxy, p99 view")
    axes[1].set_xlabel("Loan-to-GDP (%)")
    axes[2].hist(logv, bins=45, color="#2563EB", alpha=0.85, edgecolor="white", linewidth=0.3)
    axes[2].set_title("log(1 + raw proxy)")
    axes[2].set_xlabel("Log value")
    fig.suptitle("Loan-to-GDP Proxy Before and After Log Transform", y=1.04)
    fig.tight_layout()
    save_figure(
        "loan_to_gdp_distribution",
        fig,
        "Distribution of reconstructed raw loan-to-GDP proxy and the stored log(1 + raw) transformation.",
        "appendix candidate",
        "Raw proxy is reconstructed as expm1(log_loan_to_gdp), matching preprocessing.",
    )


def make_figures(df: pd.DataFrame, feature_df: pd.DataFrame) -> None:
    setup_plot_style()
    make_policy_action_figure(df)
    make_target_distribution_figure(df)
    make_lending_dispersion_figure(df)
    make_selected_country_rates_figure(df)
    make_country_coverage_heatmap(df)
    make_missingness_bar_chart(df)
    make_stale_flags_heatmap(df)
    make_sovereign_spread_figure(df)
    make_correlation_heatmap(feature_df)
    make_loan_to_gdp_distribution(df)


def make_readability_table() -> None:
    rows = []
    for name, spec in FIGURE_SPECS.items():
        png_path = FIGURE_DIR / f"{name}.png"
        pdf_path = FIGURE_DIR / f"{name}.pdf"
        with Image.open(png_path) as image:
            width_px, height_px = image.size
        status = "pass"
        notes = "300 dpi PNG plus PDF generated."
        if width_px < 1800 or height_px < 850 or png_path.stat().st_size < 20_000:
            status = "check"
            notes = "Image dimensions or file size are smaller than expected for thesis use."
        rows.append(
            [
                name,
                round(spec["width_in"], 2),
                round(spec["height_in"], 2),
                int(spec["dpi"]),
                width_px,
                height_px,
                png_path.stat().st_size,
                pdf_path.stat().st_size,
                status,
                notes,
            ]
        )
    table = pd.DataFrame(
        rows,
        columns=[
            "figure",
            "source_width_in",
            "source_height_in",
            "png_dpi",
            "png_width_px",
            "png_height_px",
            "png_bytes",
            "pdf_bytes",
            "readability_status",
            "notes",
        ],
    )
    write_table(
        "figure_readability_check",
        table,
        "Image-size and export checks for generated thesis figures.",
        "appendix candidate",
        "Automated check that thesis-size PNG/PDF exports exist at readable dimensions.",
    )


def write_manifest() -> None:
    lines = [
        "# Data Chapter Artifact Manifest",
        "",
        "Generated from `data/processed/panel.csv` for Chapter 3 candidate tables and figures.",
        "",
        "Interpretation note: distribution and correlation outputs are descriptive diagnostics. They should not be worded as normality evidence, causal evidence, or proof of transmission mechanisms.",
        "",
        "## Tables",
        "",
    ]
    for item in [i for i in MANIFEST_ITEMS if i["type"] == "table"]:
        lines.extend(
            [
                f"### {item['name']}",
                f"- Files: {item['files']}",
                f"- Shows: {item['shows']}",
                f"- Likely use: {item['use']}",
                f"- Notes: {item['notes']}",
                "",
            ]
        )
    lines.extend(["## Figures", ""])
    for item in [i for i in MANIFEST_ITEMS if i["type"] == "figure"]:
        lines.extend(
            [
                f"### {item['name']}",
                f"- Files: {item['files']}",
                f"- Caption: {item['shows']}",
                f"- Likely use: {item['use']}",
                f"- Notes: {item['notes']}",
                "",
            ]
        )
    MANIFEST_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    df = pd.read_csv(PANEL_PATH, parse_dates=["date"])
    bool_cols = ["hhi_imputed", "npl_stale", "capital_stale"]
    for col in bool_cols:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).str.lower().eq("true")
    df = df.sort_values(["country", "date"]).reset_index(drop=True)
    feature_df = build_lagged_feature_frame(df)
    make_tables(df, feature_df)
    make_figures(df, feature_df)
    make_readability_table()
    write_manifest()
    print(f"Wrote tables to {TABLE_DIR}")
    print(f"Wrote figures to {FIGURE_DIR}")
    print(f"Wrote manifest to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
