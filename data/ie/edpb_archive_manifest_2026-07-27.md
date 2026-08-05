> **Tracked snapshot.** This is a committed copy of the manifest of the
> git-ignored evidence-freeze archive at `data/ie/edpb_archive_2026-07-27/`
> (kept out of git with its PDFs and full-set tarball per decision
> 2026-07-27). The archive folder on disk is the source of record; refresh
> this copy if the archive manifest changes. Snapshot taken 2026-07-27.

# EDPB evidence-freeze archive — 2026-07-27

Archival pull of EDPB-hosted documents cited by the thesis pipeline, frozen
before submission. Motivated by the `draft review QA` session follow-up
(HANDOFF 2026-07-22): the citation chains for DV2_draft, DV3 and the census
register corroboration rested on live URLs with nothing on disk.

**Pull date:** 2026-07-27
**Method:** all PDF links resolved from the live EDPB document pages (never
constructed); downloads via curl/requests with a desktop-Chrome User-Agent and
gzip transfer encoding (`--compressed` / requests default), retried until the
file carries a `%%EOF` trailer and parses in pdfplumber. qpdf used as a second
parser; its residual warnings on some files are benign linearization-hint
mismatches, not corruption.
**Session:** Claude Code, `thesis_edpb-evidence-freeze` (2026-07-27), debug
Chrome CDP + Playwright for page navigation, curl/requests for transfers.

## Transfer-truncation finding (affects thesis §6.3)

During this pull, 5 of the 7 Article-65 binding-decision PDFs arrived
truncated when fetched WITHOUT gzip transfer encoding — several cut at exact
64-KiB multiples, no `%%EOF` trailer, "Unexpected EOF" in pdfminer. The same
files re-fetched WITH gzip (and, for one file, with retry/resume) arrived
complete and parse cleanly in pdfplumber and qpdf. Range probes confirm the
origin objects are full-length. The failure is therefore a transfer/cache
defect on the identity-encoding path of the EDPB content delivery stack, not
corruption of the stored documents. Consequence: the census claim
(`data/ie/dpc_decisions/CENSUS_README.md`, "corrupted at source", 30/427
IE-LSA register files) very likely describes the same transfer defect, and
those register files are expected to be recoverable with this method — see
the Article-60 section below for what the 2026-07-27 re-pull actually found.

## art65_binding_decisions/ — the public Article 65 corpus (7 documents)

Corpus definition: `data/ie/noyb_edpb/edpb_art65_corpus.csv` (DV2_draft layer).
Source pages: `https://www.edpb.europa.eu/documents/edpb-binding-decisions/…`
(resolved 2026-07-27; each PDF link extracted from its decision's page).

| Binding decision | Subject | File | Size | Pages | SHA-256 |
|---|---|---|---|---|---|
| EDPB BD 1/2021 | WhatsApp IE (draft €30–50M range) | `edpb_bindingdecision_202101_ie_sa_whatsapp_redacted_en.pdf` | 792,086 B | 89 | `3f5f2b6d560b3d659f3f32dc42c4cb0028e876b7bf3f8ff1a297849c1a75ef41` |
| EDPB BD 2/2022 | Instagram child users | `edpb_bindingdecision_20222_ie_sa_instagramchildusers_en.pdf` | 1,846,510 B | 65 | `6fc70fae0d45ebcd33a4522f6bca40061038cf131fa2bab6ce472c4e852899cd` |
| EDPB BD 3/2022 | Meta (Facebook service) | `edpb_bindingdecision_202203_ie_sa_meta_facebookservice_redacted_en.pdf` | 2,562,133 B | 121 | `0ede72f96d7dc052671997243bd5bf162eb1239c3d90511573724d7391641e8a` |
| EDPB BD 4/2022 | Meta (Instagram service) | `edpb_binding_decision_202204_ie_sa_meta_instagramservice_redacted_en.pdf` | 1,523,880 B | 116 | `396ef027ecb9642aa6c2b3955f31ba3eb25a8cd539dad64f079c19d05ea53810` |
| EDPB BD 5/2022 | WhatsApp (service) | `edpb_bindingdecision_202205_ie_sa_whatsapp_en.pdf` | 1,019,852 B | 69 | `80e44940bd3dfab5462ed3967f30fbf011852343eb656fb73c9a61308009de2c` |
| EDPB BD 1/2023 | Meta (Facebook EU-US transfers) | `edpb_bindingdecision_202301_ie_sa_facebooktransfers_en.pdf` | 1,733,611 B | 74 | `4f7557733c3302f6e456a65126835987cc4f8950aa225a4a6007f3694d5ecc5d` |
| EDPB BD 2/2023 | TikTok (ByteDance) children | `edpb_bindingdecision_202302_ie_sa_ttl_children_en.pdf` | 1,697,492 B | 62 | `43aaa7d345c4aff23b29274bb182a47ce842c08432f0a272b803774e240d8c70` |

Download URLs (as resolved 2026-07-27):

- https://www.edpb.europa.eu/system/files/documents/2021-09/edpb_bindingdecision_202101_ie_sa_whatsapp_redacted_en.pdf
- https://www.edpb.europa.eu/system/files/2026-04/edpb_bindingdecision_20222_ie_sa_instagramchildusers_en.pdf
- https://www.edpb.europa.eu/system/files/2026-04/edpb_bindingdecision_202203_ie_sa_meta_facebookservice_redacted_en.pdf
- https://www.edpb.europa.eu/system/files/2026-04/edpb_binding_decision_202204_ie_sa_meta_instagramservice_redacted_en.pdf
- https://www.edpb.europa.eu/system/files/documents/2023-01/edpb_bindingdecision_202205_ie_sa_whatsapp_en.pdf
- https://www.edpb.europa.eu/system/files/documents/2023-05/edpb_bindingdecision_202301_ie_sa_facebooktransfers_en.pdf
- https://www.edpb.europa.eu/system/files/documents/2023-09/edpb_bindingdecision_202302_ie_sa_ttl_children_en.pdf

## cited_final_decisions/ — PDFs cited by URL in the DV3 corpus (3 documents)

Exact URLs as cited in `data/ie/dpc_decisions/dv3_inquiry_durations.csv`.

| Cited document | File | Size | Pages | SHA-256 |
|---|---|---|---|---|
| EDPB BD 4/2022 (Instagram service; same file as art65 copy) | `edpb_binding_decision_202204_ie_sa_meta_instagramservice_redacted_en.pdf` | 1,523,880 B | 116 | `396ef027ecb9642aa6c2b3955f31ba3eb25a8cd539dad64f079c19d05ea53810` |
| DPC final decision IN-18-5-5 (Facebook, EDPB-hosted) | `facebook-18-5-5_final_decision_redacted_en.pdf` | 1,695,406 B | 188 | `56c7503009728a0418cb13ecdea6ef1204c767c48286ecb4b54d79ed116b600e` |
| DPC final decision WhatsApp (final adoption version, EDPB-hosted) | `final_adoption_version_decision_wa_redacted_1.pdf` | 1,162,344 B | 112 | `c517f570bd46b9195ebc744b3012f41ad5db1126b68a6ab5d7c7debba43fee6a` |

Cited URLs:

- https://www.edpb.europa.eu/system/files/2026-04/edpb_binding_decision_202204_ie_sa_meta_instagramservice_redacted_en.pdf
- https://www.edpb.europa.eu/system/files/2023-01/facebook-18-5-5_final_decision_redacted_en.pdf
- https://www.edpb.europa.eu/system/files/2023-01/final_adoption_version_decision_wa_redacted_1.pdf

Note: the BD 4/2022 file appears in both folders deliberately — it is a member
of the Article-65 corpus AND cited by exact URL in the DV3 corpus. Byte-identical
(same SHA-256).

## art60_register/ — IE-LSA one-stop-shop register re-pull (2026-07-27)

Full re-enumeration and re-download of the EDPB Article-60 final one-stop-shop
decisions register filtered to LSA = Ireland
(`https://www.edpb.europa.eu/registers/register-of-final-one-stop-shop-decisions_en?lsa%5B11%5D=11`).

**Headline numbers (2026-07-27):**

- 493 listing rows / **490 distinct EDPBI IDs** (3 IDs each listed twice with
  separate uploads: 2024:1251, 2023:996, 2023:972). Census pull 2026-07-06/07
  saw 427 entries.
- **487 of 490 entries downloaded complete and verified** (`%%EOF` trailer +
  pdfplumber parse; per-file SHA-256 in `pull_results_2026-07-27.csv`,
  post-retry state in `final_status_2026-07-27.csv`; count includes the
  953 hand-retrieval — 486 by script alone).
- **4 entries were undeliverable-complete after all scripted transports**
  (requests/HTTP1.1, curl/HTTP2 with retries and resume, Chrome in-page
  fetch — each attempt cut mid-stream, three at exact 64-KiB multiples).
  A hand-retrieval attempt from a second network/browser (Sarah, 2026-07-27)
  recovered ONE of the four and confirmed the other three still fail —
  the undeliverability is source-side, not client- or network-specific:
  - `EDPBI:IE:OSS:D:2021:356` (truncates at 2,029,169 B) — STILL UNDELIVERABLE
    https://www.edpb.europa.eu/system/files/2022-04/ie_2021-08_decisionpublic.pdf
    Fine-tagged (one of the 3 fine-bearing entries). Identified via its
    deliverable corrigendum (see `companion_documents/`) as **WhatsApp Ireland
    Limited**, DPC inquiry IN-18-12-2, decision adopted 2021-08-20 — i.e. the
    WhatsApp €225M decision, whose full text this archive already holds as
    `cited_final_decisions/final_adoption_version_decision_wa_redacted_1.pdf`.
  - `EDPBI:IE:OSS:D:2022:360` (3,506,176 B) — STILL UNDELIVERABLE —
    special-outcome (compliance order + reprimand)
    https://www.edpb.europa.eu/system/files/2023-01/ie_2022-04_public_decision.pdf
    Identified as **Twitter International Company** via OCR of the 6 intact
    page-scans inside the truncated copy; corroborated by the entry's
    deliverable EDPB summary (see `companion_documents/`; complaint
    2019-07-02, final decision 2022-04-27, Art 5/6/12/17, erasure-rights
    subject-matter).
  - `EDPBI:IE:OSS:D:2022:476` (1,310,720 B) — register file STILL
    UNDELIVERABLE (no companion files on its register entry; no alternative
    upload paths — probed 2026-07-27), but the decision itself was recovered
    from the **DPC decisions database** (hand-retrieved 2026-07-27:
    "Airbnb Ireland UC IN-21-3-1 Redacted Decision EN.pdf", 5,735,514 B,
    27 pp, complete; archived as
    `special_outcome_pdfs/EDPBI_IE_OSS_D_2022_476__dpc_website_airbnb_IN-21-3-1_redacted_decision.pdf`).
    Controller: **Airbnb Ireland UC** — reprimand, decision date
    2022-09-14, Berlin-DPA-referred complaint decision under s.113 /
    Article 60.
    https://www.edpb.europa.eu/system/files/2026-07/decision-no-476-1.pdf
  - `EDPBI:IE:OSS:D:2023:953` — **RECOVERED complete by hand-retrieval**
    (7,473,532 B, 20 pp; the scripted truncation at 786,432 B is an exact
    byte-prefix of the complete file, proving a delivery cut of an intact
    origin object). Controller: **Airbnb Ireland UC** (reprimand,
    2023-09-28, complaint routed via German BfDI/Berlin DPA).
    https://www.edpb.europa.eu/system/files/2026-07/decision-no-953.pdf
  Best truncated copies of the three still-undeliverable special-outcome/fine
  entries remain archived (`.TRUNCATED` suffix; 356's truncated copy is in
  the full-set tarball only).
- **Outcome facets** (per-entry membership in `outcome_map_2026-07-27.csv`):
  amicable-settlement-only 473; fine-bearing (no special outcome) 3;
  **special-outcome entries 13** (reprimand 7, no_violation 3, dismissal 2,
  compliance_order 1, no_sanction 1, some multi-tagged); 1 entry with no
  facet tags (`EDPBI:IE:OSS:D:2023:1060`).
- `special_outcome_pdfs/` holds all 13 special-outcome entries: 10 complete +
  3 truncated-evidence copies. OCR pass 2026-07-27 (ocrmypdf/tesseract;
  sidecars in `ocr_text/`, one salvaged-from-truncation transcript marked
  `.SALVAGED.txt`): controller identities recovered for **11 of 13** —
  see `special_outcome_controllers_2026-07-27.csv`. Census-firm hits:
  Twitter International Company (2022:360, compliance order + reprimand,
  salvaged from the truncated file's intact page scans), Meta Platforms
  Ireland Limited (2023:701, no violation), Microsoft Operations Ireland
  Limited (2023:1013, reprimand), Apple Distribution Limited (2024:1095,
  Danish dismissal), Apple Distribution International Limited (2024:1140,
  no sanction), Microsoft Ireland Operations Limited (2025:1659, dismissal,
  register date 2025-02-20 — exactly matching the census's AR2025-only
  Microsoft no-violation row). Non-census controllers: Ryanair DAC and
  Airbnb Ireland UC (×4). Unknown: 2022:476 and 2023:953 (truncated,
  hand-retrieval pending).

**Consequences for CENSUS_README.md / thesis §6.3 (all three register-gap
claims need revision):**

1. *"30 of 427 corrupted at source"* does NOT reproduce. Zero of the 487
   deliverable files are corrupt; the residue is 3 undeliverable entries
   (0.6%; confirmed failing from two networks/clients), and the failure is
   a delivery/transfer defect (mid-stream cuts, 64-KiB-boundary truncation
   of intact origin objects — the recovered 953 proves the truncations are
   byte-prefixes of complete files), not stored-file corruption — see the
   transfer-truncation finding above. The qualitative point survives in
   weakened form: 2 of the 3 undeliverable entries are special-outcome
   (reprimand/compliance-order) decisions, and the third is the WhatsApp
   €225M fine decision.
2. *"IE entries stop appearing after mid-2024"* no longer holds: the register
   now carries IE entries through 2025 (e.g. 2025:1659 Microsoft, decision
   date 2025), with decision PDFs uploaded 2026-07. The backlog has (at
   least partially) cleared, and the register now corroborates 2025 census
   rows that previously rested on AR2025 alone.
3. The special-outcome set is now **13**, not 11 — controller identities
   recovered for **13 of 13** (OCR + truncation salvage + hand-retrieval
   from the EDPB register and the DPC decisions database; see
   `special_outcome_controllers_2026-07-27.csv`). Census-firm hits:
   X Corp (2022:360), Meta (2023:701), Microsoft (2023:1013, 2025:1659),
   Apple (2024:1095, 2024:1140). Non-census: Airbnb Ireland UC ×6
   (all Berlin/BfDI-channel complaint decisions), Ryanair DAC ×1.

**Files:**

- `enumeration_2026-07-27.csv` — all 493 listing rows (EDPBI ID, decision
  date, PDF URL, teaser text)
- `pull_results_2026-07-27.csv` — per-file size, SHA-256, EOF/parse status,
  attempts (main pull)
- `final_status_2026-07-27.csv` — per-entry status after the unique-name
  re-fetch pass
- `outcome_map_2026-07-27.csv` — per-entry outcome facet membership
- `special_outcome_pdfs/` — 13 special-outcome decision PDFs (11 complete
  after the 953 hand-retrieval, 2 remaining `.TRUNCATED` evidence copies for
  360 and 476; 953's truncated copy retained alongside its complete file)
- `special_outcome_controllers_2026-07-27.csv` — controller identity per
  special-outcome entry (12 of 13 identified; only 2022:476 unknown) with
  recovery method per row
- `ocr_text/` — OCR sidecars for every special-outcome PDF and companion
  document (ocrmypdf/tesseract 2026-07-27; `.SALVAGED.txt` = OCR of intact
  page-scans extracted from a truncated file)
- `companion_documents/` — deliverable companion files from undeliverable
  entries, hand-retrieved 2026-07-27: the 2021:356 corrigendum (names
  WhatsApp Ireland Limited / IN-18-12-2) and the 2022:360 EDPB summary
- `SUMMARY.txt` — headline numbers as printed at assembly time (superseded
  in part by the hand-retrieval updates above; `final_status_2026-07-27.csv`
  is current)

**Full set:** every downloaded file (447 basename-keyed + 84 unique-named
re-fetches) plus the three CSVs is preserved in
`../edpb_ie_register_full_2026-07-27.tar.gz` (145 MB, next to this folder).
NOT recommended for git — suggest adding
`ASDS_thesis/data/ie/edpb_archive_2026-07-27/edpb_ie_register_full_2026-07-27.tar.gz`
to `.gitignore` or relocating it outside the repo.
