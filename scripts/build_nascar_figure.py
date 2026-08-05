"""Build the NASCAR-style sponsor grid of 13 Big Tech logos on a white background.

Downloads each company's logo from Wikipedia (via the MediaWiki API's
`prop=images` → `prop=imageinfo` chain, rasterised to PNG at 600px width),
caches to `figures/logos/<slug>.png`, then composites all 13 into
`figures/nascar_logos.png` on a 16:9 white canvas and writes a standalone
single-slide deck `presentations/nascar_thesis_sample.pptx`.

Grouping follows the thesis scope split: DMA gatekeepers (7) on top,
DSA-only VLOPs (6) on bottom.

Usage:
    python scripts/build_nascar_figure.py           # build figure + pptx (fetch if missing)
    python scripts/build_nascar_figure.py --refresh # re-download all logos
"""

from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image
from pptx import Presentation
from pptx.util import Inches

BASE = Path(__file__).resolve().parent.parent
LOGO_DIR = BASE / "figures" / "logos"
OUT = BASE / "figures" / "nascar_logos.png"
OUT_PPTX = BASE / "presentations" / "nascar_thesis_sample.pptx"

UA = "ASDS-thesis-Novotny/1.0 (academic use; snovotny@tcd.ie)"
API = "https://en.wikipedia.org/w/api.php"

# (slug, display name, explicit File: title on en.wikipedia/commons)
# Each entry hard-codes the canonical current logo file, bypassing the
# brittle page-images heuristic (which was grabbing historical, rainbow,
# or app-icon variants).
COMPANIES = [
    # DMA gatekeepers (top row group)
    ("alphabet",  "Alphabet",    "File:Alphabet Inc Logo 2015.svg"),
    ("amazon",    "Amazon",      "File:Amazon logo.svg"),
    ("apple",     "Apple",       "File:Apple logo black.svg"),
    ("bytedance", "ByteDance",   "File:ByteDance logo English.svg"),
    ("meta",      "Meta",        "File:Meta Platforms Inc. logo.svg"),
    ("microsoft", "Microsoft",   "File:Microsoft logo (2012).svg"),
    ("booking",   "Booking",     "File:Booking Holdings Inc. Logo.svg"),
    # DSA-only VLOPs (bottom row group)
    ("x_corp",    "X (Twitter)", "File:X logo 2023.svg"),
    ("snap",      "Snap",        "File:Snap Inc. logo.svg"),
    ("pinterest", "Pinterest",   "File:Pinterest Logo.svg"),
    ("alibaba",   "Alibaba",     "File:Alibaba-Group-Logo.svg"),
    ("temu",      "Temu",        "File:Temu logo.svg"),
    ("shein",     "Shein",       "File:Shein Logo 2017.svg"),
]

GATEKEEPER_SLUGS = {c[0] for c in COMPANIES[:7]}


def _api(params: dict) -> dict:
    params = {"format": "json", **params}
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def get_png_url(file_title: str, width: int = 600) -> str | None:
    """Return a PNG thumb URL for a File: title; checks commons if enwiki lacks it."""
    for endpoint in (API, "https://commons.wikimedia.org/w/api.php"):
        url = endpoint + "?" + urllib.parse.urlencode({
            "action": "query",
            "format": "json",
            "prop": "imageinfo",
            "iiprop": "url|mime",
            "iiurlwidth": str(width),
            "titles": file_title,
        })
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read())
        pages = data.get("query", {}).get("pages", {})
        if not pages:
            continue
        page = next(iter(pages.values()))
        if "missing" in page:
            continue
        ii = page.get("imageinfo", [])
        if ii:
            thumb = ii[0].get("thumburl") or ii[0].get("url")
            if thumb:
                return thumb
    return None


def fetch_logo(slug: str, file_title: str) -> Path:
    out_path = LOGO_DIR / f"{slug}.png"
    if out_path.exists() and out_path.stat().st_size > 1024:
        return out_path
    png_url = get_png_url(file_title, width=600)
    if not png_url:
        raise RuntimeError(f"{slug}: no imageinfo URL for {file_title!r}")
    req = urllib.request.Request(png_url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        out_path.write_bytes(r.read())
    print(f"  {slug:10s}  ← {file_title}")
    return out_path


def fetch_all(refresh: bool = False) -> dict[str, Path]:
    LOGO_DIR.mkdir(parents=True, exist_ok=True)
    if refresh:
        for p in LOGO_DIR.glob("*.png"):
            p.unlink()
    paths: dict[str, Path] = {}
    print("Fetching logos from Wikipedia/Commons …")
    for slug, _disp, file_title in COMPANIES:
        paths[slug] = fetch_logo(slug, file_title)
    return paths


# ──────────────────────────────────────────────────────────────
# Composite figure
# ──────────────────────────────────────────────────────────────

# 16:9 canvas (matches 13.333 × 7.5 inch PPTX slide)
FIG_W_IN = 13.333
FIG_H_IN = 7.5

# Layout: two row-groups with band labels
#   Gatekeepers (7):  single row
#   VLOPs (6):        single row
# Each logo sits in a fixed-size cell on a white background, centred and
# max-scaled with aspect preserved.


def _flatten_to_white(img: Image.Image) -> Image.Image:
    """Composite an RGBA image over a white background. No-op for RGB."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img.convert("RGBA"), mask=img.convert("RGBA").split()[-1])
        return bg
    return img.convert("RGB")


def _load_flat(path: Path) -> Image.Image:
    return _flatten_to_white(Image.open(path))


def build_figure(paths: dict[str, Path], out: Path = OUT) -> Path:
    fig = plt.figure(figsize=(FIG_W_IN, FIG_H_IN), facecolor="white", dpi=200)
    # Title strip
    fig.text(
        0.5, 0.950,
        "EU-designated Big Tech: DMA gatekeepers & DSA-only VLOPs",
        ha="center", va="center",
        fontsize=22, fontweight="bold", color="#1A2B4A", family="sans-serif",
    )
    fig.text(
        0.5, 0.908,
        "13 non-EU companies  ·  thesis sample",
        ha="center", va="center",
        fontsize=13, style="italic", color="#666666", family="sans-serif",
    )

    # Band labels sit above each row of logos, full-width centred
    fig.text(
        0.5, 0.830, "DMA gatekeepers (7)",
        ha="center", va="center",
        fontsize=14, fontweight="bold", color="#A40000", family="sans-serif",
    )
    fig.text(
        0.5, 0.425, "DSA-only VLOPs (6)",
        ha="center", va="center",
        fontsize=14, fontweight="bold", color="#A40000", family="sans-serif",
    )

    gk = [s for s in [c[0] for c in COMPANIES] if s in GATEKEEPER_SLUGS]
    vl = [s for s in [c[0] for c in COMPANIES] if s not in GATEKEEPER_SLUGS]

    def place(slugs: list[str], band_y: tuple[float, float]):
        """Place logos in a row within band_y, normalising heights so that
        tall logos (Apple) don't dominate wordmark-style logos."""
        n = len(slugs)
        x0, x1 = 0.035, 0.965
        y0, y1 = band_y
        cell_w = (x1 - x0) / n
        cell_h = y1 - y0
        # A single shared target height (in figure-fraction units) the logos
        # should visually hit. Cells taller than this shrink; wordmarks fill
        # width up to this height.
        target_h_frac = cell_h * 0.75
        for i, slug in enumerate(slugs):
            disp = next(c[1] for c in COMPANIES if c[0] == slug)
            img = _load_flat(paths[slug])
            iw, ih = img.size
            aspect = iw / ih  # >1 = wide (wordmark), <1 = tall

            cell_center_x = x0 + (i + 0.5) * cell_w
            cell_center_y = (y0 + y1) / 2

            # Convert target height from figure fraction to inches, then to
            # cell-width fraction to pick logo dimensions in figure fractions.
            max_h_frac = target_h_frac                       # fraction of figure height
            # Figure aspect: fraction-of-width per fraction-of-height
            fig_aspect = FIG_H_IN / FIG_W_IN
            # Max width allowed within the cell (leave 8% side-pad)
            max_w_frac = cell_w * 0.84

            # Logo pixel aspect is iw/ih. In figure-fraction space, one unit
            # of "image-width" = aspect × (h_frac × FIG_H_IN) / FIG_W_IN.
            # Start height-constrained; shrink width if we exceed cell width.
            h_frac = max_h_frac
            w_frac = aspect * h_frac * fig_aspect
            if w_frac > max_w_frac:
                w_frac = max_w_frac
                h_frac = (w_frac / aspect) / fig_aspect

            left = cell_center_x - w_frac / 2
            bottom = cell_center_y - h_frac / 2
            ax = fig.add_axes([left, bottom, w_frac, h_frac])
            ax.set_facecolor("white")
            ax.axis("off")
            ax.imshow(img, interpolation="lanczos", aspect="equal")
            # Name label beneath
            fig.text(
                cell_center_x, y0 - 0.015,
                disp,
                ha="center", va="top",
                fontsize=9, color="#1F1F1F", family="sans-serif",
            )

    # Two rows between title and footer; more generous than before
    place(gk, (0.52, 0.80))
    place(vl, (0.11, 0.39))

    # Footer
    fig.text(
        0.5, 0.025,
        "Sources: EU Commission DMA gatekeeper & DSA VLOP designations. "
        "Logos © respective holders; used for academic reference.",
        ha="center", va="center",
        fontsize=9, style="italic", color="#666666", family="sans-serif",
    )

    fig.savefig(out, facecolor="white", bbox_inches=None, pad_inches=0)
    plt.close(fig)
    return out


def build_pptx(figure_path: Path, out: Path = OUT_PPTX) -> Path:
    """Wrap the composite PNG as a single 16:9 slide on a white background."""
    prs = Presentation()
    prs.slide_width = Inches(FIG_W_IN)
    prs.slide_height = Inches(FIG_H_IN)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
    slide.shapes.add_picture(
        str(figure_path),
        Inches(0), Inches(0),
        width=prs.slide_width, height=prs.slide_height,
    )
    tf = slide.notes_slide.notes_text_frame
    tf.clear()
    tf.paragraphs[0].text = (
        "Thesis sample at a glance — the 13 non-EU companies the European Commission has "
        "formally designated as DMA gatekeepers or DSA-only VLOPs. Seven gatekeepers on "
        "top: Alphabet, Amazon, Apple, ByteDance, Meta, Microsoft, Booking Holdings. "
        "Six DSA-only VLOPs on the bottom: X, Snap, Pinterest, Alibaba, Temu, Shein. "
        "The sample is the EU's own regulatory-target list — no ad-hoc selection."
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="Re-download logos even if cached")
    args = ap.parse_args()
    paths = fetch_all(refresh=args.refresh)
    png_out = build_figure(paths)
    print(f"Wrote {png_out} ({png_out.stat().st_size:,} bytes)")
    pptx_out = build_pptx(png_out)
    print(f"Wrote {pptx_out} ({pptx_out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
