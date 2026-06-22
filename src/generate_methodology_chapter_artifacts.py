"""Generate thesis-ready figures used in the methodology chapter.

Two figures are produced, each as a single panel so it can sit beside the text
that explains it:
  - evaluation_timeline.pdf : the outer expanding-window evaluation (Section 6.2)
  - inner_validation.pdf    : the inner validation that selects settings (Section 6.3)

Outputs go to both the artifact source folder
(outputs/thesis/methodology_chapter/figures) and the folder the thesis compiles
from (overleaf_thesis/figures/methodology). The style matches the Chapter 3
recreations in src/figures_ch3_recreate.py.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Patch


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "outputs" / "thesis" / "methodology_chapter" / "figures"
OVERLEAF_DIR = ROOT / "overleaf_thesis" / "figures" / "methodology"

TRAIN_COLOR = "#1D4ED8"
VALIDATION_COLOR = "#D08A35"
TEST_COLOR = "#9D3C3C"
GRID_COLOR = "#D8D8D8"


def setup_style():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "legend.fontsize": 9,
            "savefig.facecolor": "white",
        }
    )


def add_period(ax, y, start, end, color, height=0.64, label=None):
    ax.barh(y, end - start, left=start, height=height, color=color,
            edgecolor="white", linewidth=0.8, label=label, zorder=3)


def style_axis(ax, title, yticks, ylabels, xlim, xticks):
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", pad=6)
    ax.set_yticks(yticks, labels=ylabels)
    ax.set_xlim(*xlim)
    ax.set_xticks(xticks)
    ax.tick_params(axis="both", length=0)
    ax.grid(axis="x", color=GRID_COLOR, linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color("#777777")
    ax.set_xlabel("Calendar year", fontsize=9)


def save(fig, name):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OVERLEAF_DIR.mkdir(parents=True, exist_ok=True)
    for directory in [OUTPUT_DIR, OVERLEAF_DIR]:
        fig.savefig(directory / f"{name}.pdf", bbox_inches="tight", facecolor="white")
    fig.savefig(OUTPUT_DIR / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_outer_window():
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    test_years = list(range(2013, 2026))
    n = len(test_years)
    for i, test_year in enumerate(test_years):
        y = n - 1 - i
        add_period(ax, y, 2003, test_year, TRAIN_COLOR, height=0.68)
        add_period(ax, y, test_year, test_year + 1, TEST_COLOR, height=0.68)
    style_axis(
        ax,
        "Expanding-window evaluation: each model trains only on earlier months",
        list(range(n)),
        [str(year) for year in reversed(test_years)],
        xlim=(2003, 2026),
        xticks=[2003, 2007, 2011, 2015, 2019, 2023],
    )
    ax.legend(
        handles=[Patch(facecolor=TRAIN_COLOR, label="Training"),
                 Patch(facecolor=TEST_COLOR, label="Test")],
        loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False,
    )
    fig.tight_layout()
    save(fig, "evaluation_timeline")


def generate_inner_validation():
    fig, ax = plt.subplots(figsize=(7.4, 2.7))
    rows = [
        ("Validation: 2020", 2020, VALIDATION_COLOR),
        ("Validation: 2021", 2021, VALIDATION_COLOR),
        ("Validation: 2022", 2022, VALIDATION_COLOR),
        ("Final test: 2023", 2023, TEST_COLOR),
    ]
    y_positions = [3, 2, 1, 0]
    for (label, block_year, block_color), y in zip(rows, y_positions):
        add_period(ax, y, 2017, block_year, TRAIN_COLOR, height=0.6)
        add_period(ax, y, block_year, block_year + 1, block_color, height=0.6)
    ax.set_ylim(-0.6, 3.95)
    ax.text(2017.05, 3.8, "training extends back to 2003 (not shown)",
            fontsize=7.5, color="#666666", va="bottom")
    style_axis(
        ax,
        "Choosing settings for the 2023 fold",
        y_positions,
        [row[0] for row in rows],
        xlim=(2017, 2024),
        xticks=[2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024],
    )
    ax.legend(
        handles=[Patch(facecolor=TRAIN_COLOR, label="Training"),
                 Patch(facecolor=VALIDATION_COLOR, label="Validation"),
                 Patch(facecolor=TEST_COLOR, label="Test")],
        loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, frameon=False,
    )
    fig.tight_layout()
    save(fig, "inner_validation")


if __name__ == "__main__":
    setup_style()
    generate_outer_window()
    generate_inner_validation()
