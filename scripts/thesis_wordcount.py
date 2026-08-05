"""Per-section body word counter for draft/thesis.md.

Counting rules (spec 2026-07-08-thesis-full-draft-design.md §10.4):
body = sections from '## 1.' up to '## References'; headings, HTML
comments, table lines, and code fences never count; the abstract is
reported separately; references and appendices are ignored.
"""
import re
import sys

WORD_LIMIT = 10_000


def _mask_fences(text: str) -> str:
    """Blank out fenced code blocks (fence markers included) document-wide.

    Runs before the H2 heading split so a '## ' line inside a fence can
    never spawn a spurious section or desync per-section fence state.
    """
    kept = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            kept.append("")
            continue
        kept.append("" if in_fence else line)
    return "\n".join(kept)


def _strip_noncounting(text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    kept = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") or stripped.startswith("#"):
            continue
        kept.append(line)
    return "\n".join(kept)


def count_sections(text: str) -> dict:
    counts: dict = {"_abstract": 0}
    # Mask fenced regions first, then split at every H2 heading, keeping titles.
    parts = re.split(r"^## +(.+?)\s*$", _mask_fences(text), flags=re.MULTILINE)
    # parts = [preamble, title1, body1, title2, body2, ...]
    body_total = 0
    in_body = False
    for title, body in zip(parts[1::2], parts[2::2]):
        n = len(_strip_noncounting(body).split())
        if title == "Abstract":
            counts["_abstract"] = n
            continue
        if re.match(r"1\.", title):
            in_body = True
        if title == "References" or title.startswith("Appendix") or title.startswith("Appendices"):
            in_body = False
        if in_body:
            counts[title] = n
            body_total += n
    counts["_body_total"] = body_total
    return counts


def main(path: str) -> int:
    with open(path, encoding="utf-8") as fh:
        counts = count_sections(fh.read())
    for title, n in counts.items():
        if not title.startswith("_"):
            print(f"{title}: {n}")
    print(f"ABSTRACT: {counts.get('_abstract', 0)}")
    total = counts["_body_total"]
    print(f"BODY TOTAL: {total} (limit {WORD_LIMIT})")
    return 1 if total > WORD_LIMIT else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "draft/thesis.md"))
