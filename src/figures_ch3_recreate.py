"""Recreate two Chapter 3 figures at thesis quality.

Outputs are written to both the artifact source folder
(outputs/thesis/data_chapter/figures) and the folder the thesis compiles from
(overleaf_thesis/figures/data_chapter). Data source: data/processed/panel.csv.

Figures recreated:
  1. country_coverage_heatmap  -- countries ordered by first observation, so the
     late euro-area entrants form a clean staircase and the gaps are visibly
     concentrated at the start of the sample.
  2. lending_rate_dispersion_over_time -- median and middle-50% band of country
     rates with the common ECB policy rate, single shared legend, more room.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "panel.csv"
OUT_DIRS = [
    ROOT / "outputs" / "thesis" / "data_chapter" / "figures",
    ROOT / "overleaf_thesis" / "figures" / "data_chapter",
]
for d in OUT_DIRS:
    d.mkdir(parents=True, exist_ok=True)

COUNTRY_NAMES = {
    "AT": "Austria", "BE": "Belgium", "CY": "Cyprus", "DE": "Germany",
    "EE": "Estonia", "ES": "Spain", "FI": "Finland", "FR": "France",
    "GR": "Greece", "IE": "Ireland", "IT": "Italy", "LT": "Lithuania",
    "LU": "Luxembourg", "LV": "Latvia", "MT": "Malta", "NL": "Netherlands",
    "PT": "Portugal", "SI": "Slovenia", "SK": "Slovakia",
}

TEAL = "#0F766E"
GREY = "#EEF0F2"
GREY_EDGE = "#D1D5DB"
BLUE = "#1D4ED8"
BAND = "#93C5FD"
INK = "#111827"


def setup_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 11,
        "axes.labelsize": 9.5,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "savefig.facecolor": "white",
    })


def save(name, fig):
    for d in OUT_DIRS:
        fig.savefig(d / f"{name}.pdf", bbox_inches="tight")
        fig.savefig(d / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def coverage_heatmap(df):
    nfc = df["lending_rate_nfc"].notna()
    hh = df["lending_rate_hh"].notna()
    assert nfc.equals(hh), "NFC and household availability masks differ"

    months = sorted(df["date"].unique())
    # Order countries by first observed month (earliest first), then by name.
    starts = (df[nfc].groupby("country")["date"].min())
    order = (
        pd.DataFrame({"country": starts.index, "start": starts.values})
        .assign(name=lambda x: x["country"].map(COUNTRY_NAMES))
        .sort_values(["start", "name"])
        ["country"].tolist()
    )

    mat = (
        df.assign(available=nfc.astype(int))
        .pivot(index="country", columns="date", values="available")
        .loc[order, months]
    )

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.imshow(mat.values, aspect="auto", interpolation="nearest",
              cmap=ListedColormap([GREY, TEAL]), vmin=0, vmax=1)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([COUNTRY_NAMES[c] for c in order])
    ax.set_ylim(len(order) - 0.5, -0.5)  # earliest entrants at the top
    tick_pos = [i for i, d in enumerate(months)
                if pd.Timestamp(d).month == 1 and pd.Timestamp(d).year % 2 == 1]
    ax.set_xticks(tick_pos)
    ax.set_xticklabels([pd.Timestamp(months[i]).strftime("%Y") for i in tick_pos])
    ax.tick_params(length=0)
    ax.grid(False)
    ax.set_title("Availability of the Lending-Rate Series, by Country")
    ax.legend(
        handles=[Patch(facecolor=TEAL, label="Observed"),
                 Patch(facecolor=GREY, edgecolor=GREY_EDGE, label="Not yet available")],
        loc="upper center", bbox_to_anchor=(0.5, -0.10), frameon=False, ncol=2)
    fig.tight_layout()
    save("country_coverage_heatmap", fig)


def dispersion_figure(df):
    policy = df.drop_duplicates("date").sort_values("date")[["date", "policy_rate"]]
    policy["date"] = pd.to_datetime(policy["date"])
    fig, axes = plt.subplots(2, 1, figsize=(7.4, 5.6), sharex=True)
    panels = [("lending_rate_nfc", "Non-financial corporations"),
              ("lending_rate_hh", "House purchase")]
    for ax, (col, title) in zip(axes, panels):
        stats = (df.groupby("date")[col]
                 .agg(q25=lambda x: x.quantile(0.25), median="median",
                      q75=lambda x: x.quantile(0.75))
                 .reset_index())
        stats["date"] = pd.to_datetime(stats["date"])
        stats = stats.merge(policy, on="date", how="left")
        ax.fill_between(stats["date"], stats["q25"], stats["q75"],
                        color=BAND, alpha=0.45, label="Middle 50% of countries")
        ax.plot(stats["date"], stats["median"], color=BLUE, lw=2.0,
                label="Median across countries")
        ax.plot(stats["date"], stats["policy_rate"], color=INK, lw=1.4,
                linestyle="--", label="ECB policy rate")
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.set_ylabel("Rate, percentage points")
        ax.margins(x=0.01)
    axes[-1].xaxis.set_major_locator(mdates.YearLocator(2))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, 1.005))
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save("lending_rate_dispersion_over_time", fig)


def main():
    setup_style()
    df = pd.read_csv(PANEL)
    coverage_heatmap(df)
    dispersion_figure(df)
    print("Recreated coverage and dispersion figures in:")
    for d in OUT_DIRS:
        print("  ", d)


if __name__ == "__main__":
    main()
