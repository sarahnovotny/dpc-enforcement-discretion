"""GDPR enforcement time series — fine count + total value per year, stacked by country.

Produces figures/enforcement_timeseries.png for slide 7 of the progress-seminar draft.
Also mirrored into notebooks/eu_01_eda.ipynb; this script is the source-of-truth.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "enforcement" / "enforcement_tracker_eu27.csv"
OUT = ROOT / "figures" / "enforcement_timeseries.png"

YEARS = list(range(2018, 2026))  # exclude 2026 partial
TOP_COUNTRIES = ["IE", "FR", "IT", "ES", "DE", "RO", "PL"]  # union of top-5 by value and top-5 by count

# Ireland distinct (narrative anchor), rest from tab10
PALETTE = {
    "IE": "#d62728",  # red
    "FR": "#1f77b4",
    "IT": "#2ca02c",
    "ES": "#ff7f0e",
    "DE": "#9467bd",
    "RO": "#8c564b",
    "PL": "#e377c2",
    "Other": "#7f7f7f",
}
ORDER = ["IE", "FR", "IT", "ES", "DE", "RO", "PL", "Other"]


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)
    df = df[df["year"].isin(YEARS)]
    df["country_group"] = df["country_code"].where(df["country_code"].isin(TOP_COUNTRIES), "Other")
    return df


def pivot_count(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["year", "country_group"]).size().unstack(fill_value=0)
    return g.reindex(index=YEARS, columns=ORDER, fill_value=0)


def pivot_value(df: pd.DataFrame) -> pd.DataFrame:
    v = df.dropna(subset=["fine_eur_numeric"])
    g = v.groupby(["year", "country_group"])["fine_eur_numeric"].sum().unstack(fill_value=0)
    return g.reindex(index=YEARS, columns=ORDER, fill_value=0) / 1e6  # → €M


def stacked_bar(ax, pivot: pd.DataFrame, ylabel: str, title: str) -> None:
    bottom = np.zeros(len(pivot))
    x = pivot.index.values
    for col in ORDER:
        vals = pivot[col].values
        ax.bar(x, vals, bottom=bottom, color=PALETTE[col], label=col, width=0.75, edgecolor="white", linewidth=0.4)
        bottom = bottom + vals
    ax.set_title(title, fontsize=12, loc="left", pad=10)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Year")
    ax.set_xticks(YEARS)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def main() -> None:
    df = load()
    count_p = pivot_count(df)
    value_p = pivot_value(df)

    fig, (ax_count, ax_value) = plt.subplots(1, 2, figsize=(13, 5), sharex=True)
    stacked_bar(ax_count, count_p, "Fines (count)", "A. Annual GDPR fine count")
    stacked_bar(ax_value, value_p, "Fine value (€ millions)", "B. Annual GDPR fine value")

    handles, labels = ax_value.get_legend_handles_labels()
    # Reverse so IE sits at top of legend (matches top of stack visually)
    fig.legend(
        handles[::-1], labels[::-1],
        loc="center right", bbox_to_anchor=(1.0, 0.5),
        frameon=False, title="Country",
    )

    fig.suptitle(
        "GDPR enforcement, EU-27, 2018–2025",
        fontsize=14, fontweight="bold", x=0.02, ha="left",
    )
    fig.text(
        0.02, 0.01,
        "Source: CMS GDPR Enforcement Tracker. 'Other' = 19 remaining EU-27 states. "
        "2026 excluded (partial year).",
        fontsize=8, color="#555",
    )
    fig.tight_layout(rect=[0, 0.03, 0.9, 0.96])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=160, bbox_inches="tight")
    print(f"wrote {OUT.relative_to(ROOT)}")
    print(f"count totals by year:\n{count_p.sum(axis=1).to_string()}")
    print(f"\nvalue totals (€M) by year:\n{value_p.sum(axis=1).round(1).to_string()}")
    print(f"\nIE share of total value: {value_p['IE'].sum() / value_p.sum().sum():.1%}")


if __name__ == "__main__":
    main()
