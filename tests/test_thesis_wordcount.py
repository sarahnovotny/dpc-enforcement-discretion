"""Tests for scripts/thesis_wordcount.py."""
import textwrap

import thesis_wordcount

FIXTURE = textwrap.dedent("""\
    # Title of Thesis

    ## Abstract

    Ten words exactly are in this abstract sentence right here.

    ## 1. Introduction

    <!-- status: drafted -->
    Five words in this paragraph.

    | col | col2 |
    |---|---|
    | tables | ignored |

    ## 2. Theory

    Three words here. And four more words.

    ## References

    - Never counted (2026). *Ignored.*

    ## Appendix A

    Appendix words never count.
    """)


def test_section_counts():
    counts = thesis_wordcount.count_sections(FIXTURE)
    assert counts["1. Introduction"] == 5
    assert counts["2. Theory"] == 7


def test_body_total_excludes_abstract_refs_appendices():
    counts = thesis_wordcount.count_sections(FIXTURE)
    assert counts["_body_total"] == 12
    assert counts["_abstract"] == 10


FIXTURE_FENCED = textwrap.dedent("""\
    # Title of Thesis

    ## 1. Introduction

    Two words before.

    ```
    ## Fake heading
    References words here
    ```

    Two words after.

    ## 2. Theory

    Three words counted here now.

    ## References

    - Never counted (2026). *Ignored.*
    """)


def test_fenced_heading_does_not_split_sections():
    counts = thesis_wordcount.count_sections(FIXTURE_FENCED)
    # Fenced content (including the fake heading line) never counts.
    assert counts["1. Introduction"] == 6
    # A '## ' line inside a fence must not spawn a spurious section.
    assert "Fake heading" not in counts
    # Later real sections still count into the body total.
    assert counts["2. Theory"] == 5
    assert counts["_body_total"] == 11
    # _abstract is always present, even with no Abstract section.
    assert counts["_abstract"] == 0
