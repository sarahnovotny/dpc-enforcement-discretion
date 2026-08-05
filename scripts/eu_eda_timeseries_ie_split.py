"""GDPR enforcement time series with IE split by controller type.

Splits the Irish DPC bar into:
  - IE-cross-border: fines against thesis-sample multinationals (10 of 13 companies EU-HQ'd in IE)
  - IE-domestic: everything else (Irish banks, universities, public bodies, etc.)

This visualises HANDOFF open question 1 (one-stop-shop distortion): Ireland's €4B is
largely cross-border cases whose data subjects live outside Ireland.

Produces figures/enforcement_timeseries_ie_split.png.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "eu" / "enforcement" / "enforcement_tracker_eu27.csv"
OUT = ROOT / "figures" / "enforcement_timeseries_ie_split.png"

YEARS = list(range(2018, 2026))
TOP_COUNTRIES = ["FR", "IT", "ES", "DE", "RO", "PL"]  # IE handled separately

# Controller-name substrings that map to the thesis sample (case-insensitive).
# Based on data/eu/manual/hq_locations.csv — 13 companies, DMA gatekeepers + DSA VLOPs.
THESIS_ALIASES = [
    "alphabet", "google",
    "amazon",
    "apple",
    "bytedance", "tiktok",
    "meta", "facebook", "instagram", "whatsapp",
    "microsoft", "linkedin",
    "booking",
    "x corp", "twitter",
    "snap",
    "pinterest",
    "alibaba", "aliexpress",
    "pdd", "temu",
    "shein", "roadget",
]

STACK_ORDER = ["IE-cross-border", "IE-domestic", "FR", "IT", "ES", "DE", "RO", "PL", "Other"]
PALETTE = {
    "IE-cross-border": "#d62728",  # deep red — narrative anchor
    "IE-domestic":     "#f4a6a4",  # rose
    "FR":              "#1f77b4",
    "IT":              "#2ca02c",
    "ES":              "#ff7f0e",
    "DE":              "#9467bd",
    "RO":              "#8c564b",
    "PL":              "#e377c2",
    "Other":           "#7f7f7f",
}


def is_thesis_sample(controller: str) -> bool:
    if not isinstance(controller, str):
        return False
    low = controller.lower()
    return any(a in low for a in THESIS_ALIASES)


def classify(row: pd.Series) -> str:
    cc = row["country_code"]
    if cc == "IE":
        return "IE-cross-border" if is_thesis_sample(row["controller"]) else "IE-domestic"
    if cc in TOP_COUNTRIES:
        return cc
    return "Other"


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)
    df = df[df["year"].isin(YEARS)]
    df["stack_key"] = df.apply(classify, axis=1)
    return df


def pivot(df: pd.DataFrame, value_col: str | None) -> pd.DataFrame:
    if value_col is None:
        g = df.groupby(["year", "stack_key"]).size().unstack(fill_value=0)
    else:
        v = df.dropna(subset=[value_col])
        g = v.groupby(["year", "stack_key"])[value_col].sum().unstack(fill_value=0)
        g = g / 1e6
    return g.reindex(index=YEARS, columns=STACK_ORDER, fill_value=0)


def stacked_bar(ax, pvt: pd.DataFrame, ylabel: str, title: str) -> None:
    bottom = np.zeros(len(pvt))
    for col in STACK_ORDER:
        vals = pvt[col].values
        ax.bar(pvt.index.values, vals, bottom=bottom, color=PALETTE[col],
               label=col, width=0.75, edgecolor="white", linewidth=0.4)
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
    count_p = pivot(df, value_col=None)
    value_p = pivot(df, value_col="fine_eur_numeric")

    fig, (ax_count, ax_value) = plt.subplots(1, 2, figsize=(14, 5), sharex=True)
    stacked_bar(ax_count, count_p, "Fines (count)", "A. Annual GDPR fine count")
    stacked_bar(ax_value, value_p, "Fine value (\u20ac millions)", "B. Annual GDPR fine value")

    handles, labels = ax_value.get_legend_handles_labels()
    fig.legend(handles[::-1], labels[::-1], loc="center right",
               bbox_to_anchor=(1.0, 0.5), frameon=False, title="Country / IE split")

    fig.suptitle("GDPR enforcement, EU-27, 2018\u20132025  \u2014  Irish DPC split by controller type",
                 fontsize=14, fontweight="bold", x=0.02, ha="left")
    fig.text(0.02, 0.01,
             "Source: CMS GDPR Enforcement Tracker; thesis-sample aliases from data/eu/manual/hq_locations.csv. "
             "'IE-cross-border' = IE-issued fines against the 13 DMA/DSA-designated non-EU-HQ companies. "
             "'Other' = 19 remaining EU-27 states. 2026 excluded (partial year).",
             fontsize=8, color="#555")
    fig.tight_layout(rect=[0, 0.04, 0.87, 0.96])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=160, bbox_inches="tight")
    print(f"wrote {OUT.relative_to(ROOT)}")

    ie_cb = value_p["IE-cross-border"].sum()
    ie_dom = value_p["IE-domestic"].sum()
    total = value_p.sum().sum()
    print(f"\nIE-cross-border value: \u20ac{ie_cb:,.1f}M ({ie_cb/total:.1%} of EU-27 total)")
    print(f"IE-domestic value:     \u20ac{ie_dom:,.1f}M ({ie_dom/total:.1%} of EU-27 total)")
    print(f"IE total:              \u20ac{ie_cb+ie_dom:,.1f}M ({(ie_cb+ie_dom)/total:.1%} of EU-27 total)")

    ie_cb_n = count_p["IE-cross-border"].sum()
    ie_dom_n = count_p["IE-domestic"].sum()
    print(f"\nIE-cross-border count: {int(ie_cb_n)}")
    print(f"IE-domestic count:     {int(ie_dom_n)}")

    ie = df[df["country_code"] == "IE"]
    flagged = ie[ie["stack_key"] == "IE-cross-border"]
    print("\nIE-cross-border controllers (unique):")
    for c in sorted(flagged["controller"].unique()):
        print(f"  - {c}")


if __name__ == "__main__":
    main()
