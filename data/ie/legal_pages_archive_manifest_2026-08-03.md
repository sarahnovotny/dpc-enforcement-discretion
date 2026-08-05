# Legal pages evidence-freeze — GDPR consolidated text (2026-08-03)

**What this is.** A frozen copy of the primary text the thesis cites most and had
never archived: the consolidated General Data Protection Regulation. Companion to
`legal_pages_archive_manifest_2026-07-29.md`, which froze the OIC decision, EDPB
Urgent Binding Decision 01/2023, COM(2024) 357, both Schrems judgments and the
fiscal series.

**Why it was added (PROCESS_LOG entry 71).** Three reasons, in order of weight:

1. **A dangling verification.** `HANDOFF.md` records that §6.2 was founded on
   "verbatim primary text verified before drafting (EUR-Lex consolidated GDPR,
   sha256 `bb9d269c…`)". No such file was kept, and the recorded hash is truncated,
   so the claim could not be checked even if the file resurfaced. The hash below
   replaces it with a complete one over an artifact that exists.
2. **§6.2 rests on an exhaustive claim.** That subsection enumerates the
   Regulation's public-access duties — Articles 76(2), 70(1)(y), 59 and 54(2) — and
   concludes that none reaches a national authority's own case handling. An
   exhaustive negative is the kind a reader re-checks, and until now there was
   nothing local to re-check it against.
3. **It bit in practice.** On 2026-08-03, verifying §4.3's Article 83(4)/(5) claim
   could not be done from repository artifacts. The EUR-Lex full-text fetch returned
   truncated, and the check ended on `gdpr-info.eu`, a mirror. Everywhere else this
   project holds to primary-source-plus-verbatim-quote.

**Counter-argument, recorded rather than suppressed.** The GDPR is the most stable
and most available legal text this project cites. EUR-Lex will not vanish the way
the EDPB register truncates or `cro.ie` returns 403. This closes an evidence chain
rather than guarding against loss, and the marginal risk removed is small.

## Version

**Consolidated**, not the original OJ publication. CELEX `02016R0679-20160504`. The
consolidated text incorporates the corrigendum of 23 May 2018 (OJ L 127, 23.5.2018);
article numbering is unchanged from the original, but wording differs in places, so
"which version" is a question a replicator would reasonably ask. The reference-list
entry cites the original publication (OJ L 119, 4.5.2016); this archive is the
consolidated reading text and the two are recorded here as distinct.

## Files

Directory `data/ie/legal_pages_archive_2026-08-03/` is git-ignored; this manifest is
tracked.

| file | source URL | bytes | sha256 | method |
|---|---|---|---|---|
| `gdpr_consolidated_02016R0679-20160504.html` | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02016R0679-20160504 | 464,599 | `1be194443e9dfd09e9f7c098547fe73edbc4d20507a22227b104b4a989e66bed` | curl, HTTP 200, gzip transfer |
| `gdpr_consolidated_landing.html` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02016R0679-20160504 | 711,440 | `8583a69b5f1ac12cbf2b579534eccf738afdcb5bed43ceddf0b903138ac31d6c` | curl, HTTP 200, gzip transfer |

Retrieved 2026-08-03. Plain-text extraction of the full-text file yields 193,565
characters.

## Content verification

Every provision the thesis relies on was confirmed present in the archived
full-text file before the hash was recorded, by plain-text search after tag
stripping. Twelve checks, twelve passes:

| provision | where the thesis uses it | verified string |
|---|---|---|
| Art 83(4) cap | §4.3 size confound | "10 000 000 EUR, or in the case of an undertaking, up to 2 % of the total worldwide annual turnover" |
| Art 83(5) cap | §4.3 size confound | "20 000 000 EUR, or in the case of an undertaking, up to 4 % of the total worldwide annual turnover" |
| "whichever is higher" | §4.3 (see note below) | present |
| Art 56 main establishment | §3 one-stop-shop | "the supervisory authority of the main establishment" |
| Art 60 cooperation | §3, §4.2 amicable settlements | "shall cooperate with the other supervisory authorities concerned" |
| Art 65 dispute resolution | §3, §5.4 R24 | "Dispute resolution by the Board" |
| Art 66 urgency | §6.2 UBD 01/2023 | "Urgency procedure" |
| Art 59 activity reports | §6.2 accountability | "annual report on its activities" |
| Art 54(2) professional secrecy | §6.2 accountability | "professional secrecy" |
| Art 70(1)(y) register | §6.2 accountability | "register of decisions" |
| Art 76 confidentiality | §6.2 accountability | "Confidentiality" |
| corrigendum marker | version identification | present |

## Two findings from the verification

**1. Article 83(4)/(5) is a "whichever is higher" cap, not a percentage.** Both
paragraphs read "administrative fines up to [10/20] 000 000 EUR, **or** in the case
of an undertaking, up to [2/4] % of the total worldwide annual turnover of the
preceding financial year, **whichever is higher**". The ceiling is therefore a
function of firm size only where the percentage limb binds, which for undertakings
of this panel's scale it always does. §4.3 stated the cap as "a percentage of the
firm's worldwide annual turnover" without that scoping. **Corrected by the author on
2026-08-03**, which now reads "For undertakings this large, Articles 83(4) and 83(5)
cap a GDPR penalty at a percentage…", making the sample-dependence explicit.

**2. Article 59's itemisation is permissive, not mandatory.** The text reads that the
annual report "**may** include a list of types of infringement notified and types of
measures taken in accordance with Article 58(2)". §6.2 currently says the authority
"owes the public one annual activity report, which **need only** list types of
infringement and measure". That gloss implies the list is the required floor; the
Regulation makes even the list optional. The thesis claim was therefore directionally
correct and, if anything, conservative about how thin the duty is, while the wording
overstated what Article 59 requires. **Corrected by the author on 2026-08-03** to "which
need list nothing beyond types of infringement and measure", which states the ceiling of
the requirement without implying a floor.

## Licence

EUR-Lex content is reusable under Commission Decision 2011/833/EU with source
acknowledgement. Both files are therefore publishable, though the directory stays
git-ignored on size grounds and this manifest is the tracked record.
