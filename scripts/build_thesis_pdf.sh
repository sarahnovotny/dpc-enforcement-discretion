#!/usr/bin/env bash
# Build a submission PDF from draft/thesis.md.
#
#   ./scripts/build_thesis_pdf.sh [output.pdf]
#
# Default outputs, both git-ignored, since the PDFs are derived artifacts and
# draft/thesis.md is the source of record:
#   draft/Dissertation_Novotny_25377750.pdf           the thesis
#   draft/Dissertation_Abstract_Novotny_25377750.pdf  the separate abstract (para 95)
#
# Toolchain: pandoc + xelatex. xelatex rather than pdflatex because the document
# carries 17 distinct non-ASCII characters and pdflatex cannot set them. The
# preamble is scripts/thesis_pdf_header.tex; read its comments before changing
# any of it, since each package there fixes a specific failure found in the log.
#
# Fails loud on: missing toolchain, a pandoc error, a missing output file, an
# empty text layer, or any overfull box wider than OVERFULL_LIMIT_PT. That last
# gate is the point of the script -- a default pandoc run produces a PDF that
# looks fine in a viewer while a table runs 5cm off the page, and nothing tells
# you unless you read the LaTeX log.
#
# Typescript settings implement paragraph 85 of Trinity's "Guidelines for the
# Submission of Theses and Dissertations" (July 2025) -- see the comment at
# PANDOC_ARGS. Paragraph 95's separate abstract is produced and gated below.
#
# NOT handled here: the coversheet, which carries the taught-programme
# declaration under ASDS handbook section 3.1.3 and is a separate signed PDF; and
# no table of contents is generated. Paragraphs 91 and 93 (research-degree
# declaration, formal acknowledgements) were checked against the handbook and do
# not apply to a taught-programme dissertation.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/draft/thesis.md"
HEADER="$ROOT/scripts/thesis_pdf_header.tex"
# Submission filenames follow the convention already used by the Draft-1
# exports in "draft submission/": Dissertation_<descriptor>_Novotny_25377750.pdf.
OUT="${1:-$ROOT/draft/Dissertation_Novotny_25377750.pdf}"
ABSTRACT_BASENAME="Dissertation_Abstract_Novotny_25377750.pdf"
OVERFULL_LIMIT_PT=5

for tool in pandoc xelatex; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "FAIL: $tool not found on PATH." >&2
    echo "      xelatex ships with TeX Live / MacTeX; pandoc via 'brew install pandoc'." >&2
    exit 1
  }
done
[ -f "$SRC" ]    || { echo "FAIL: source not found: $SRC" >&2; exit 1; }
[ -f "$HEADER" ] || { echo "FAIL: preamble not found: $HEADER" >&2; exit 1; }

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# Typescript settings follow Trinity's "Guidelines for the Submission of Theses
# and Dissertations" (July 2025), paragraph 85, which governs theses submitted
# electronically: A4 pages, black typescript of not less than 10 point,
# line-spacing at one and a half or double, a gutter margin of not less than
# 35 mm, and not less than 20 mm on the other three sides. The gutter is the
# binding edge, so it is the left margin for single-sided output.
#
# Do not drop papersize=a4. Pandoc's LaTeX default is letterpaper, so omitting
# it silently produces a US Letter PDF that satisfies nothing in paragraph 85
# and looks correct in every viewer.
PANDOC_ARGS=(
  "$SRC"
  --standalone
  -H "$HEADER"
  -V papersize=a4
  -V geometry:left=35mm
  -V geometry:right=20mm
  -V geometry:top=20mm
  -V geometry:bottom=20mm
  -V fontsize=11pt
  -V linestretch=1.5
  -V colorlinks=true
  -V linkcolor=black
  -V urlcolor=black
)

# Route through .tex so the LaTeX log can be inspected. Building straight to PDF
# hides the log, and the log is where the overflow gate reads from.
pandoc "${PANDOC_ARGS[@]}" -o "$WORK/thesis.tex"

# Twice, so any forward references settle.
( cd "$WORK" && xelatex -interaction=nonstopmode thesis.tex >/dev/null 2>&1 || true )
( cd "$WORK" && xelatex -interaction=nonstopmode thesis.tex >/dev/null 2>&1 || true )

[ -f "$WORK/thesis.pdf" ] || {
  echo "FAIL: xelatex produced no PDF. Last errors:" >&2
  grep -A3 '^!' "$WORK/thesis.log" 2>/dev/null | head -40 >&2
  exit 1
}

# Dropped glyphs are silent in the PDF; catch them from the log.
MISSING=$(grep -c 'Missing character' "$WORK/thesis.log" 2>/dev/null || true)
MISSING=${MISSING:-0}
if [ "$MISSING" -gt 0 ]; then
  echo "FAIL: $MISSING dropped glyph(s) -- characters are missing from the PDF." >&2
  grep -oE 'Missing character: There is no .' "$WORK/thesis.log" | sort -u >&2
  echo "      Add a \\newunicodechar mapping to $HEADER for each." >&2
  exit 1
fi

WORST=$(grep 'Overfull \\hbox' "$WORK/thesis.log" 2>/dev/null \
        | sed -E 's/.*\(([0-9.]+)pt too wide.*/\1/' | sort -rn | head -1 || true)
WORST=${WORST:-0}
COUNT=$(grep -c 'Overfull \\hbox' "$WORK/thesis.log" 2>/dev/null || true)
COUNT=${COUNT:-0}
if [ "$(printf '%.0f' "$WORST")" -gt "$OVERFULL_LIMIT_PT" ]; then
  echo "FAIL: content runs off the page. Worst overfull box ${WORST}pt (limit ${OVERFULL_LIMIT_PT}pt), $COUNT total." >&2
  grep -B1 -A2 'Overfull \\hbox' "$WORK/thesis.log" | head -30 >&2
  exit 1
fi

PAGES=$(grep -oE 'Output written on thesis\.pdf \([0-9]+ pages' "$WORK/thesis.log" | grep -oE '[0-9]+' | head -1)
mkdir -p "$(dirname "$OUT")"
cp "$WORK/thesis.pdf" "$OUT"

if command -v pdftotext >/dev/null 2>&1; then
  CHARS=$(pdftotext "$OUT" - 2>/dev/null | wc -c | tr -d ' ')
  [ "$CHARS" -gt 50000 ] || { echo "FAIL: text layer only $CHARS chars; expected >50000." >&2; exit 1; }
  echo "OK  $OUT  ${PAGES:-?} pages, ${CHARS} chars of text, ${COUNT} overfull (worst ${WORST}pt), 0 dropped glyphs"
else
  echo "OK  $OUT  ${PAGES:-?} pages, ${COUNT} overfull (worst ${WORST}pt), 0 dropped glyphs"
fi

# ---------------------------------------------------------------------------
# Separate abstract PDF, per paragraph 95: "One copy of an abstract, with A4
# formatting, must be submitted as a separate PDF file with the electronic
# theses... The abstract must contain the title of the thesis and the author's
# full names as a heading and may be single spaced."
#
# The text is extracted from draft/thesis.md at build time rather than kept in a
# second file, so the two can never disagree. Single-spaced (permitted, and it
# keeps this to one page); one page is enforced below.
# ---------------------------------------------------------------------------
ABS_OUT="$(dirname "$OUT")/$ABSTRACT_BASENAME"
ABS_MD="$WORK/abstract.md"

python3 - "$SRC" "$ABS_MD" <<'PYEOF'
import re, sys
src, out = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()

title = re.search(r'^# (.+)$', t, re.M).group(1).strip()
body  = re.search(r'^## Abstract\s*\n(.*?)(?=^## )', t, re.M | re.S).group(1).strip()
if not body:
    sys.exit("FAIL: abstract section is empty in the source.")

# Author's full name is not in thesis.md, whose byline carries only the student
# number. CITATION.cff is the repository's record of it.
cff = open(re.sub(r'draft/thesis\.md$', 'CITATION.cff', src), encoding="utf-8").read()
given  = re.search(r'given-names:\s*(.+)', cff).group(1).strip()
family = re.search(r'family-names:\s*(.+)', cff).group(1).strip()

open(out, "w", encoding="utf-8").write(
    f"# {title}\n\n**{given} {family}**\n\n"
    "MSc Applied Social Data Science, Trinity College Dublin.\n\n"
    f"## Abstract\n\n{body}\n"
)
PYEOF

pandoc "$ABS_MD" --standalone -H "$HEADER" \
  -V papersize=a4 -V geometry:margin=20mm -V fontsize=11pt -V linestretch=1.0 \
  -o "$WORK/abstract.tex"
( cd "$WORK" && xelatex -interaction=nonstopmode abstract.tex >/dev/null 2>&1 || true )

[ -f "$WORK/abstract.pdf" ] || { echo "FAIL: abstract PDF not produced." >&2; exit 1; }
ABS_MISSING=$(grep -c 'Missing character' "$WORK/abstract.log" 2>/dev/null || true)
[ "${ABS_MISSING:-0}" -eq 0 ] || { echo "FAIL: $ABS_MISSING dropped glyph(s) in the abstract." >&2; exit 1; }

ABS_PAGES=$(grep -oE 'Output written on abstract\.pdf \([0-9]+ page' "$WORK/abstract.log" | grep -oE '[0-9]+' | head -1)
ABS_PAGES=${ABS_PAGES:-0}
[ "$ABS_PAGES" -eq 1 ] || {
  echo "FAIL: abstract is $ABS_PAGES pages; paragraph 95 expects a single sheet." >&2
  echo "      Shorten the abstract in draft/thesis.md, or reduce leading here." >&2
  exit 1
}
cp "$WORK/abstract.pdf" "$ABS_OUT"
ABS_WORDS=$(printf '%s' "$(sed -n '/^## Abstract/,$p' "$ABS_MD" | tail -n +2)" | wc -w | tr -d ' ')
echo "OK  $ABS_OUT  1 page, ${ABS_WORDS} words, title and author in the heading"
