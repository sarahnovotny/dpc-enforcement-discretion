# IE Pivot Transition Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute the in-session transition (steps 1–4 of the spec) to pivot the dissertation to an Ireland-focused, firm × year design while preserving all EU-27 work as Chapter 1 backdrop.

**Architecture:** Symmetric-but-minimal Option-3 restructure (eu_/ie_ namespacing); supersede-marked old proposal alongside a new one; PROCESS_LOG entry 27 marks the pivot decision; CLAUDE.md / README / HANDOFF / REPRODUCE / DATA_SOURCES / references.md all updated to reflect new design. No code is written in this transition; that begins in the post-session implementation arc (steps 5–11 of the spec).

**Tech Stack:** git, bash (mv / mkdir), markdown, MemPalace MCP. Optional: research-check-staleness skill for the staleness sweep.

**Spec:** `docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`

**Working in:** main branch directly (no worktree). Doc-heavy changes, low risk; consistent with this repo's recent commit pattern.

---

## File Structure

### Files moved or renamed (Task 1)

**Data subdirectories:**
| Current | New |
|---|---|
| `data/lobbying/` | `data/eu/lobbying/` |
| `data/enforcement/` | `data/eu/enforcement/` |
| `data/orbis/` | `data/eu/orbis/` |
| `data/wgi/` | `data/eu/wgi/` |
| `data/manual/` | `data/eu/manual/` |
| `data/_staging/` | `data/eu/_staging/` |
| `data/corporate_presence/` | `data/eu/corporate_presence/` |
| `data/eurostat/` | `data/eu/eurostat/` |
| `data/processed/` | `data/eu/processed/` |
| `data/orbis_company_list.txt` | `data/eu/orbis_company_list.txt` |

**Scripts:**
| Current | New |
|---|---|
| `scripts/assemble_panel.py` | `scripts/assemble_eu_panel.py` |
| `scripts/collect_enforcement_tracker.py` | `scripts/collect_eu_enforcement_tracker.py` |
| `scripts/run_preliminary_ols.py` | `scripts/eu_run_preliminary_ols.py` |
| `scripts/build_pptx.py` | `scripts/build_eu_seminar_pptx.py` |
| `scripts/build_pptx_10min.py` | `scripts/build_eu_seminar_10min_pptx.py` |
| `scripts/eda_timeseries_ie_split.py` | `scripts/eu_eda_timeseries_ie_split.py` |
| `scripts/collect_lobbyfacts_history.py` | `scripts/collect_eu_lobbyfacts_history.py` |
| `scripts/collect_transparency_register_history.py` | `scripts/collect_eu_transparency_register_history.py` |
| `scripts/collect_dpa_resources.py` | `scripts/collect_eu_dpa_resources.py` |

**Notebooks:**
| Current | New |
|---|---|
| `notebooks/01_eda.ipynb` | `notebooks/eu_01_eda.ipynb` |
| `notebooks/02_ols.ipynb` | `notebooks/eu_02_ols.ipynb` |

**Left alone (scope-agnostic or generic source scripts):**
- `scripts/build_nascar_figure.py`, `scripts/collect_wgi.py`, `scripts/collect_eurostat.py`, `scripts/collect_lobbyfacts.py`, `scripts/collect_sec_exhibit21.py`, `scripts/process_orbis.py`, `scripts/validate_orbis.py`, `scripts/eda_timeseries.py`
- `data/data_collection_plan.md` (cross-scope plan; updated content not path)

### Files created

| Path | Purpose |
|---|---|
| `data/ie/cro/` (dir) | CRO filings per firm-year |
| `data/ie/lobbying_ie/` (dir) | lobbying.ie returns |
| `data/ie/dpc_foi/` (dir) | FOI request + responses |
| `data/ie/noyb_edpb/` (dir) | complaints reconstruction (Path B) |
| `data/ie/cso/` (dir) | IE GNI*, sector employment |
| `outputs/ie/` (dir) | IE analysis outputs |
| `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md` | New dissertation proposal |

### Files modified

| Path | What changes |
|---|---|
| `proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md` | Add SUPERSEDED header pointing to new proposal |
| `PROCESS_LOG.md` | Add entry 27 (pivot decision) |
| `CLAUDE.md` | New RQ, scope, hypotheses; updated repo structure; spec/proposal pointers |
| `README.md` | New project orientation |
| `HANDOFF.md` | Post-pivot Day-1 actions list |
| `REPRODUCE.md` | Update path references post-rename; add Stages 9–11 (IE collection / panel / analysis) |
| `DATA_SOURCES.md` | Update path references post-rename; add IE-specific sources section |
| `references.md` | Add new lit (Carpenter & Moss, Bamberger & Mulligan, Lynskey, Veale & Borgesius, Bennett & Raab, Kwak, ICCL, Mantelero) |

---

## Task 1: Repo restructure (Option 3 moves and renames)

**Files:** all paths in the "Files moved or renamed" tables above.

- [ ] **Step 1: Verify clean working tree before restructuring**

```bash
cd /Users/sarahnovotny/Github/research/ASDS_thesis
git status --short
```

Expected: empty output (clean tree). If anything is uncommitted, stop and ask Sarah how to handle it.

- [ ] **Step 2: Create the eu/ container directory**

```bash
mkdir -p data/eu
```

- [ ] **Step 3: Move data subdirectories under data/eu/**

```bash
git mv data/lobbying data/eu/lobbying
git mv data/enforcement data/eu/enforcement
git mv data/orbis data/eu/orbis
git mv data/wgi data/eu/wgi
git mv data/manual data/eu/manual
git mv data/_staging data/eu/_staging
git mv data/corporate_presence data/eu/corporate_presence
git mv data/eurostat data/eu/eurostat
git mv data/processed data/eu/processed
git mv data/orbis_company_list.txt data/eu/orbis_company_list.txt
```

- [ ] **Step 4: Verify data restructure**

```bash
ls data/
ls data/eu/
```

Expected `ls data/`: `data_collection_plan.md  eu` (and any gitignored leftovers like raw-XML)
Expected `ls data/eu/`: 9 subdirs + `orbis_company_list.txt`

- [ ] **Step 5: Rename the 9 EU-scope scripts**

```bash
git mv scripts/assemble_panel.py scripts/assemble_eu_panel.py
git mv scripts/collect_enforcement_tracker.py scripts/collect_eu_enforcement_tracker.py
git mv scripts/run_preliminary_ols.py scripts/eu_run_preliminary_ols.py
git mv scripts/build_pptx.py scripts/build_eu_seminar_pptx.py
git mv scripts/build_pptx_10min.py scripts/build_eu_seminar_10min_pptx.py
git mv scripts/eda_timeseries_ie_split.py scripts/eu_eda_timeseries_ie_split.py
git mv scripts/collect_lobbyfacts_history.py scripts/collect_eu_lobbyfacts_history.py
git mv scripts/collect_transparency_register_history.py scripts/collect_eu_transparency_register_history.py
git mv scripts/collect_dpa_resources.py scripts/collect_eu_dpa_resources.py
```

- [ ] **Step 6: Rename the 2 EU-scope notebooks**

```bash
git mv notebooks/01_eda.ipynb notebooks/eu_01_eda.ipynb
git mv notebooks/02_ols.ipynb notebooks/eu_02_ols.ipynb
```

- [ ] **Step 7: Create the new IE directory structure**

```bash
mkdir -p data/ie/cro data/ie/lobbying_ie data/ie/dpc_foi data/ie/noyb_edpb data/ie/cso outputs/ie
```

These are empty dirs — git won't track them. Add `.gitkeep` files so the structure is visible in the repo.

```bash
touch data/ie/cro/.gitkeep data/ie/lobbying_ie/.gitkeep data/ie/dpc_foi/.gitkeep data/ie/noyb_edpb/.gitkeep data/ie/cso/.gitkeep outputs/ie/.gitkeep
```

- [ ] **Step 8: Update internal hardcoded paths in renamed scripts**

Renamed scripts may reference each other or reference moved data dirs internally. Identify and update:

```bash
grep -rn "data/lobbying\|data/enforcement\|data/orbis\|data/wgi\|data/manual\|data/_staging\|data/corporate_presence\|data/eurostat\|data/processed" scripts/ notebooks/ 2>/dev/null
```

Expected output: zero matches once you fix them. For each match found, update with `Edit` to use the new `data/eu/...` path.

Also check for cross-script imports that would break:

```bash
grep -rn "from assemble_panel\|import assemble_panel\|from collect_enforcement_tracker\|from run_preliminary_ols\|from build_pptx\|from eda_timeseries_ie_split\|from collect_lobbyfacts_history\|from collect_transparency_register_history\|from collect_dpa_resources" scripts/ notebooks/ 2>/dev/null
```

Expected: zero matches (these scripts are standalone). If any match found, update the import.

- [ ] **Step 9: Update gitignore patterns to reflect new paths**

```bash
grep "data/lobbying\|data/enforcement\|presentations/.*pptx" .gitignore
```

Update any matched lines to reference `data/eu/lobbying/...` and `data/eu/enforcement/...`. Common entries to find:
- `data/lobbying/_raw_history/` → `data/eu/lobbying/_raw_history/`
- `data/enforcement/enforcement_tracker_raw.csv` → `data/eu/enforcement/enforcement_tracker_raw.csv`

Use `Edit` on `.gitignore` to update each match.

- [ ] **Step 10: Verify restructure by running a smoke test**

Pick one renamed script and run its `--help` (if it has one) or just import-check it:

```bash
source ~/Github/python3.12-venv/bin/activate
python -c "import ast; ast.parse(open('scripts/assemble_eu_panel.py').read())"
python -c "import ast; ast.parse(open('scripts/eu_run_preliminary_ols.py').read())"
```

Expected: no output (parse succeeded). If `SyntaxError`, the script has an internal path issue from step 8.

- [ ] **Step 11: Commit the restructure**

```bash
git add -A
git status --short
git commit -m "$(cat <<'EOF'
thesis: Option-3 restructure for IE pivot — eu_/ie_ namespacing

Moves all EU-scope data subdirs under data/eu/ and renames 9
scope-specific scripts + 2 notebooks with eu_ prefix. Creates
data/ie/{cro,lobbying_ie,dpc_foi,noyb_edpb,cso}/ + outputs/ie/
scaffolding for the IE pivot data work.

Scope-agnostic scripts (collect_wgi, collect_eurostat,
collect_lobbyfacts, collect_sec_exhibit21, process_orbis,
validate_orbis, eda_timeseries, build_nascar_figure) left untouched.

Spec: docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md
Plan: docs/superpowers/plans/2026-05-03-thesis-ie-pivot-transition.md

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
git status
```

Expected: clean tree post-commit.

---

## Task 2: Staleness sweep

**Files:** `CLAUDE.md`, `README.md`, `REPRODUCE.md`, `DATA_SOURCES.md`, `HANDOFF.md`, `references.md`, plus any notebook markdown cells.

The restructure has invalidated dozens of cross-references. Use the research-check-staleness skill to find every stale path.

- [ ] **Step 1: Invoke research-check-staleness**

```
Skill: research-check-staleness
```

The skill runs deterministic greps for the renamed paths/scripts. Pass it the rename list from Task 1.

- [ ] **Step 2: Generate the rename map for the skill input**

The skill will need this exact input. Save it to a temp scratch file:

```bash
cat > /tmp/rename_map.txt <<'EOF'
data/lobbying → data/eu/lobbying
data/enforcement → data/eu/enforcement
data/orbis → data/eu/orbis
data/wgi → data/eu/wgi
data/manual → data/eu/manual
data/_staging → data/eu/_staging
data/corporate_presence → data/eu/corporate_presence
data/eurostat → data/eu/eurostat
data/processed → data/eu/processed
data/orbis_company_list.txt → data/eu/orbis_company_list.txt
scripts/assemble_panel.py → scripts/assemble_eu_panel.py
scripts/collect_enforcement_tracker.py → scripts/collect_eu_enforcement_tracker.py
scripts/run_preliminary_ols.py → scripts/eu_run_preliminary_ols.py
scripts/build_pptx.py → scripts/build_eu_seminar_pptx.py
scripts/build_pptx_10min.py → scripts/build_eu_seminar_10min_pptx.py
scripts/eda_timeseries_ie_split.py → scripts/eu_eda_timeseries_ie_split.py
scripts/collect_lobbyfacts_history.py → scripts/collect_eu_lobbyfacts_history.py
scripts/collect_transparency_register_history.py → scripts/collect_eu_transparency_register_history.py
scripts/collect_dpa_resources.py → scripts/collect_eu_dpa_resources.py
notebooks/01_eda.ipynb → notebooks/eu_01_eda.ipynb
notebooks/02_ols.ipynb → notebooks/eu_02_ols.ipynb
EOF
```

- [ ] **Step 3: Run the deterministic grep manually as a backup check**

Even with the skill, run a direct sweep so you can validate the skill's output:

```bash
grep -rn "data/lobbying\|data/enforcement\|data/orbis\|data/wgi\|data/manual/\|data/_staging\|data/corporate_presence\|data/eurostat\|data/processed\|orbis_company_list.txt\|assemble_panel.py\|collect_enforcement_tracker.py\|run_preliminary_ols.py\|build_pptx.py\|build_pptx_10min.py\|eda_timeseries_ie_split.py\|collect_lobbyfacts_history.py\|collect_transparency_register_history.py\|collect_dpa_resources.py\|notebooks/01_eda.ipynb\|notebooks/02_ols.ipynb" \
  --include="*.md" --include="*.py" --include="*.ipynb" \
  CLAUDE.md README.md REPRODUCE.md DATA_SOURCES.md HANDOFF.md references.md notebooks/ scripts/ 2>/dev/null
```

This emits every line in any of the listed files that still mentions a stale path.

- [ ] **Step 4: Update each stale reference**

For each match from Step 3, use `Edit` on the file to replace the old path with the new one.

**Important exception:** Do NOT update `PROCESS_LOG.md`. Historical entries are canonical snapshots in time and reference paths as they existed at the time of the entry. Adding a SUPERSEDES line in entry 27 (Task 4) is the correct way to mark the path change in the historical record, not retroactive edits.

Also do NOT update `private_notes/` (gitignored) or `presentations/2026-04-17-progress-seminar.md` (a presentation script that references its build path; either leave it or update to the new `build_eu_seminar_pptx.py` — your call).

- [ ] **Step 5: Re-run the grep to verify zero stale references**

```bash
grep -rn "data/lobbying\|data/enforcement\|data/orbis\|data/wgi\|data/manual/\|data/_staging\|data/corporate_presence\|data/eurostat\|data/processed\|orbis_company_list.txt\|assemble_panel.py\|collect_enforcement_tracker.py\|run_preliminary_ols.py\|build_pptx.py\|build_pptx_10min.py\|eda_timeseries_ie_split.py\|collect_lobbyfacts_history.py\|collect_transparency_register_history.py\|collect_dpa_resources.py\|notebooks/01_eda.ipynb\|notebooks/02_ols.ipynb" \
  --include="*.md" --include="*.py" --include="*.ipynb" \
  CLAUDE.md README.md REPRODUCE.md DATA_SOURCES.md HANDOFF.md references.md notebooks/ scripts/ 2>/dev/null
```

Expected: zero output. (If anything remains, re-edit until it does.)

- [ ] **Step 6: Commit the staleness sweep**

```bash
git add -A
git status --short
git commit -m "$(cat <<'EOF'
thesis: staleness sweep post-restructure — update path references

research-check-staleness sweep over CLAUDE.md, README.md,
REPRODUCE.md, DATA_SOURCES.md, HANDOFF.md, references.md, and
notebook markdown cells. All stale data/ + scripts/ + notebooks/
path references updated to new eu_/ie_ namespacing.

PROCESS_LOG.md historical entries intentionally preserved as
canonical snapshots; entry 27 (Task 4 of plan) carries the
SUPERSEDES line for the path change.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Task 3: Mark old proposal as SUPERSEDED + write new proposal

**Files:**
- Modify: `proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md`
- Create: `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`

- [ ] **Step 1: Add SUPERSEDED header to old proposal**

Use `Read` then `Edit` to prepend a header block to `proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md`. The header goes immediately after the title, before any other content:

```markdown
> **STATUS — SUPERSEDED 2026-05-03.**
> This proposal describes the original EU-27 cross-national design (2026-04-07).
> The dissertation pivoted to an Ireland-focused, firm × year design on 2026-05-03 following
> the 2026-04-22 progress seminar. The EU-27 work is preserved in this repository as Chapter 1
> backdrop motivating the IE deep-dive.
>
> **Current proposal:** [`Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`](Dissertation_Proposal_IE_Pivot_Novotny_25377750.md)
> **Pivot decision:** PROCESS_LOG entry 27 (2026-05-03)
> **Design spec:** [`docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`](../docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md)
```

- [ ] **Step 2: Write the new proposal**

Create `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md` using the spec sections 1–7 as the basis. Target length: ~1500–2000 words (dissertation-proposal scale, not paper-abstract scale). Structure:

1. **Title** — *Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion*
2. **Author + ID** — Sarah Novotny, 25377750
3. **Status** — Active proposal (supersedes 2026-04-07 EU-27 design)
4. **Abstract** (~150 words) — pivot motivation, RQ, claim shape, expected contribution
5. **Background** (from spec §1) — what the prior design found, what it didn't, why narrow to IE
6. **Research question and hypotheses** (from spec §2) — RQ + H1/H2/H3 + claim shape
7. **Unit, sample, geography, time** (from spec §3) — including the methodological note on continuous-IE-presence operationalization and OSS inclusion
8. **Variables and data sources** (from spec §4) — variable table + IE GDP denominator note
9. **Estimation approach** (from spec §5) — three specs side-by-side + PPML + WCB + power caveats
10. **Literature** (from spec §6) — carry-over + new core + DPA-discretion construct (procedural primary)
11. **Timeline** — week-by-week from spec §8 post-session arc (steps 5–11), placed against the dissertation deadline
12. **Risks and mitigations** — FOI dependency (E-hybrid + degradation criterion); CRO data cost; X Corp / ByteDance entity continuity; small N=13 cluster inference

Pull the prose from the spec and adapt for academic-proposal voice (less spec-jargon, more narrative). Include cited sources inline (Stigler 1971; Carpenter & Moss 2014; etc.) and a reference list at the end matching `references.md`.

- [ ] **Step 3: Verify both proposals exist and old has SUPERSEDED header**

```bash
ls -la proposals/
head -15 proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md
head -15 proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md
```

Expected: both files present; old file shows the SUPERSEDED block at top; new file shows the new title.

- [ ] **Step 4: Commit the proposal work**

```bash
git add proposals/
git commit -m "$(cat <<'EOF'
thesis: new IE-pivot proposal + supersede header on EU-27 proposal

Writes proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md
based on the IE pivot design spec. Marks the original
EU-27 proposal as SUPERSEDED with cross-link to the new proposal,
PROCESS_LOG entry 27, and the design spec.

Spec: docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Task 4: PROCESS_LOG entry 27 + MemPalace drawer

**Files:**
- Modify: `PROCESS_LOG.md`

- [ ] **Step 1: Read the existing entry-26 footer to match style**

```bash
sed -n '794,795p' PROCESS_LOG.md
```

Note the section divider style (`---`).

- [ ] **Step 2: Read the "Pending / open items" section to understand current state**

```bash
sed -n '836,847p' PROCESS_LOG.md
```

Entry 27 will partially close some of these (the EU-27 OLS items become legacy; the TR ODP items remain open under the IE design).

- [ ] **Step 3: Insert entry 27 between the "## 2026-04-22" section and the "## Pending / open items" section**

Use `Edit` to add the new entry immediately after entry 26 (the last `---` divider before `## Pending / open items not yet decided`).

The entry text:

```markdown
## 2026-05-03

### 27. Pivot to Ireland-focused firm × year design; preserve EU-27 work as Chapter 1 backdrop

**DECISION:** Pivot the dissertation from a cross-national EU-27 panel to an Ireland-focused firm × year design. The 13 EU-designated firms become the unit-cohort; the per-firm IE economic footprint (CRO turnover and employment, lobbying.ie activity) becomes the IV; per-firm DPC enforcement intensity (count, €, processing time, complaint-conversion ratio) becomes the DV. The EU-27 panel and all associated work (entries 1–26) are reframed as Chapter 1 backdrop, not abandoned.

The repository is restructured in place (Option 3, symmetric-but-minimal): all EU-scope data subdirs moved under `data/eu/`; nine EU-scope scripts and two notebooks renamed with `eu_` prefix; `data/ie/{cro,lobbying_ie,dpc_foi,noyb_edpb,cso}/` and `outputs/ie/` created; one staleness sweep across CLAUDE.md, README.md, REPRODUCE.md, DATA_SOURCES.md, HANDOFF.md, and references.md.

**Context:** Three pressures converged. (1) The 2026-04-22 progress seminar surfaced direction toward narrower, deeper engagement with the IE case. (2) The peer-review pass (entry 26) committed PPML primary + wild-cluster bootstrap inference precisely because N=27 with 3 treated clusters is structurally weak; going to firm × year inside one country trades cross-national variation for a sample where the unit of analysis is the actor with the alleged regulatory relationship and the data sources are richer per unit (CRO filings, lobbying.ie returns, DPC FOI). (3) The most distinctive empirical finding from the EU-27 work was the IE+ES enforcement concentration; building the dissertation around investigating *why* IE carries the weight is intellectually unified with what the data actually shows.

**Why:** The pivot preserves rather than discards. The EU-27 panel becomes the empirical motivation for the IE deep-dive in Chapter 1 ("here is the EU enforcement landscape; IE+ES carry ~80% of fine value; here is why an IE-focused investigation is warranted"). The 13-firm sample carries forward unchanged; the geographic scope narrows; the unit of analysis changes from country-year to firm-year. H1 (suppression — *not supported* in the EU-27 work) is restated at the firm-year level: does within-IE per-firm footprint predict per-firm enforcement intensity? H2 (capacity-not-capture) is the alternative. H3 (concentrated-scrutiny) carries over from entries 22+24 with revised framing.

C-primary, B-fallback. PPML + WCB inference (committed in entry 26) carries directly into the IE design and is even more important given N=13 firms (smaller than N=27 countries). Three specifications run side-by-side (pooled / firm-FE+year-FE / random-effects-with-Hausman) so the cross-firm and within-firm readings are both transparently reported.

**Resolution:**

- Design spec: `docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`
- Implementation plan (in-session transition): `docs/superpowers/plans/2026-05-03-thesis-ie-pivot-transition.md`
- New proposal: `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`
- Original proposal marked SUPERSEDED: `proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md`
- Repo restructured in place; all path references updated; PROCESS_LOG historical entries 1–26 left untouched as canonical snapshots
- Top-level docs (CLAUDE.md, README.md, HANDOFF.md, REPRODUCE.md, DATA_SOURCES.md, references.md) updated to reflect new design

**Limitation:**

- The pivot proposal is written ahead of confirmed stakeholder (supervisor / committee) alignment on this direction. Seminar Q&A may have surfaced direction but is not yet logged in this repository's diary. Confirming alignment is an explicit next-action in the post-pivot HANDOFF.
- DV4 (complaints-to-enforcement conversion ratio) is FOI-dependent. The hybrid path (FOI primary, noyb+EDPB-register reconstruction in parallel, enforcement-only as floor) is committed; degradation criterion is locked at 8 weeks post-FOI-filing.
- N=13 firm clusters is below the asymptotic regime for cluster-robust inference. Wild-cluster bootstrap is the remedy but acknowledges the limit, not transcends it.
- Slow-moving CRO-filing IVs (turnover, employment year-over-year) limit the within-firm identifying variation in firm-FE specs. Lobbying activity (lobbying.ie returns count) is more time-variable and likely carries the within-firm signal more than turnover/employment.

**SUPERSEDES:**

- Original proposal `proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md` (2026-04-07) — design narrowed from EU-27 cross-national to IE-only firm × year. Original is preserved with a SUPERSEDED header pointing here.
- Working title "Does Market Power Suppress Regulation? Big Tech Lobbying and the Enforcement Gap in EU Digital Sovereignty" → "Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion".
- HANDOFF.md "Next action (post-seminar)" items (a)–(e) are partially absorbed: TR ODP cross-validation (item c) becomes a robustness check rather than a critical-path item; PPML and wild-cluster bootstrap commitments (item e) carry forward; Day-2 Mo1 / M3 items (item d) are deferred to the EU-27 chapter draft, not the active pipeline.
- File paths cited in entries 1–26: those entries are preserved as historical record. New paths apply to all post-2026-05-03 work.

**Cross-reference:** Entries 16, 17, 20, 21, 22, 23, 24, 26 (EU-27 design and analysis trajectory that motivated the pivot); entry 7 (original lobbying source discovery; lobbying.ie now joins as a third source); entry 11 (X Corp withdrawal — entity-continuity rule applies in the new design); entry 25 (TR ODP cross-validation now a post-pivot robustness item, not critical path).
```

- [ ] **Step 4: Verify entry 27 lands in the right place**

```bash
grep -n "^### 27\|^### 26\|^## Pending" PROCESS_LOG.md
```

Expected: `### 27` line should appear AFTER `### 26` and BEFORE `## Pending`.

- [ ] **Step 5: Update the palace filing status footer**

The palace filing status section currently ends with the entry-26 status line. Add a new line for entry 27.

Use `Edit` to add a new bullet immediately beneath the entry-26 status line:

```markdown
**As of 2026-05-03 (`thesis pivot` session):** Entry 27 added (IE pivot decision) and filed to the palace under `wing=asds_thesis, room=decisions`.
```

Do NOT attempt to retroactively update the older "Rooms:" summary line listing entry numbers per room — that line was last comprehensively updated for entries 1–19, and incremental rebuilding it for 20+ is out-of-scope for this transition.

- [ ] **Step 6: File entry 27 to MemPalace**

Use the MemPalace MCP tool:

```
mcp__mempalace__mempalace_add_drawer(
    wing="asds_thesis",
    room="decisions",
    source_file="ASDS_thesis/PROCESS_LOG.md",
    added_by="claude-code",
    content=<full entry 27 DECISION block from Step 3>,
)
```

Note the returned drawer ID for the commit message.

- [ ] **Step 7: Commit entry 27**

```bash
git add PROCESS_LOG.md
git commit -m "$(cat <<'EOF'
thesis: PROCESS_LOG entry 27 — IE pivot decision

Logs the pivot from EU-27 cross-national to IE firm × year design.
Preserves EU-27 work as Chapter 1 backdrop; restructures repo
in place (Option 3, symmetric-but-minimal); commits to PPML
primary + wild-cluster-bootstrap inference (carry-over from
entry 26 peer review); commits to C-primary B-fallback claim
shape contingent on DPC FOI response.

Filed to MemPalace wing=asds_thesis, room=decisions.

Spec: docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md
Plan: docs/superpowers/plans/2026-05-03-thesis-ie-pivot-transition.md
Proposal: proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Task 5: Update CLAUDE.md and README.md

**Files:**
- Modify: `CLAUDE.md`
- Modify: `README.md`

- [ ] **Step 1: Update CLAUDE.md — Project Overview section**

Use `Read` then `Edit`. Replace the current overview block (RQ + title) with:

```markdown
## Project Overview

MSc Political Science dissertation (Sarah Novotny, student ID 25377750) investigating whether Big Tech's economic footprint in Ireland predicts the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission (DPC).

**Title**: *Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion*

**Core RQ**: Does Big Tech's economic footprint in Ireland predict the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission?

**Pivot history (2026-05-03)**: This is a revised design. The original proposal (`proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md`, marked SUPERSEDED) tested the EU-27 cross-national version of the question; preliminary OLS did not support H1 (suppression) at the country level, but the data surfaced an IE+ES enforcement concentration (IE alone 68% of EU fine value) that motivates the firm-level IE deep-dive. The EU-27 work is preserved as Chapter 1 backdrop. See PROCESS_LOG entry 27 + design spec at `docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`.
```

- [ ] **Step 2: Update CLAUDE.md — Repository Structure section**

Replace the existing tree with:

```markdown
## Repository Structure

```
ASDS_thesis/
├── proposals/
│   ├── Dissertation_Proposal_Lobbying_Novotny_25377750.md   (SUPERSEDED 2026-05-03)
│   └── Dissertation_Proposal_IE_Pivot_Novotny_25377750.md   (active)
├── docs/superpowers/
│   ├── specs/2026-05-03-thesis-ie-pivot-design.md           (design spec)
│   └── plans/2026-05-03-thesis-ie-pivot-transition.md       (transition plan)
├── data/
│   ├── eu/                  # EU-27 work (Chapter 1 backdrop)
│   │   ├── lobbying/, enforcement/, orbis/, wgi/, manual/,
│   │   ├── _staging/, corporate_presence/, eurostat/, processed/
│   │   └── orbis_company_list.txt
│   └── ie/                  # IE pivot data
│       ├── cro/             # CRO filings per firm-year
│       ├── lobbying_ie/     # lobbying.ie returns
│       ├── dpc_foi/         # DPC FOI request + responses
│       ├── noyb_edpb/       # complaints reconstruction
│       └── cso/             # IE GNI*, sector employment
├── notebooks/
│   ├── eu_01_eda.ipynb, eu_02_ols.ipynb         (EU-27 work)
│   └── ie_*.ipynb                                (IE pivot, post-pivot)
├── scripts/
│   ├── assemble_eu_panel.py, eu_run_preliminary_ols.py,
│   │   collect_eu_*.py, build_eu_seminar_*pptx.py,
│   │   eu_eda_timeseries_ie_split.py             (EU-27 collectors/builders)
│   ├── collect_wgi.py, collect_eurostat.py,
│   │   collect_lobbyfacts.py, collect_sec_exhibit21.py,
│   │   process_orbis.py, validate_orbis.py,
│   │   eda_timeseries.py, build_nascar_figure.py (scope-agnostic)
│   └── collect_ie_*.py, assemble_ie_panel.py     (IE pivot, post-pivot)
└── outputs/
    ├── preliminary_ols.md   (EU-27 results, kept)
    └── ie/                  (IE results, post-pivot)
```
```

- [ ] **Step 3: Update CLAUDE.md — Research Design section**

Replace existing "Research Design" block with the new design from spec §2–§5. Keep it as a *summary* (~30 lines), not the full spec.

- [ ] **Step 4: Update CLAUDE.md — Session History section**

Append a new bullet at the bottom of the Session History list:

```markdown
- **Session `thesis pivot`** (2026-05-03): Pivot to IE-focused firm × year design. Repo restructured in place (Option 3, symmetric-but-minimal); new proposal written; PROCESS_LOG entry 27 filed; top-level docs updated. EU-27 work preserved as Chapter 1 backdrop. See spec at `docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`.
```

- [ ] **Step 5: Update README.md**

Read current README, then revise the project framing and pointers. Key updates:

- Title and one-line description → reflect new RQ
- "Status" or equivalent block → mention the 2026-05-03 pivot, link to spec + new proposal + PROCESS_LOG entry 27
- File-pointer table → reflect renamed paths
- Any results summary → caveat that EU-27 results are preserved as backdrop, IE results are post-pivot

If the README has a "What's in here" section, mirror the new repo structure from CLAUDE.md.

- [ ] **Step 6: Verify both files updated correctly**

```bash
grep -c "IE\|Ireland\|firm × year\|2026-05-03" CLAUDE.md README.md
grep -c "Lobbying_Novotny" CLAUDE.md README.md
```

First grep: expect non-zero (new content present). Second grep: expect references only as SUPERSEDED context, not as the active design.

- [ ] **Step 7: Commit**

```bash
git add CLAUDE.md README.md
git commit -m "$(cat <<'EOF'
thesis: update CLAUDE.md + README for IE pivot

Project overview, repo structure, research design summary,
and session history all updated to reflect the 2026-05-03 pivot
to an Ireland-focused, firm × year design. Original EU-27
framing referenced only as historical context with link to
SUPERSEDED proposal.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Task 6: Update HANDOFF.md

**Files:**
- Modify: `HANDOFF.md`

The current HANDOFF is the pre-seminar 2026-04-22 snapshot. Rewrite it as the post-pivot Day-1 handoff so a future session can pick up the IE pipeline work cleanly.

- [ ] **Step 1: Read the existing HANDOFF**

```bash
wc -l HANDOFF.md
head -15 HANDOFF.md
```

- [ ] **Step 2: Replace the HANDOFF with a post-pivot version**

Use `Write` to overwrite. New content:

```markdown
# HANDOFF — ASDS Thesis (post-pivot)

**Scenario:** session → next session
**Author:** Sarah Novotny (assisted by Claude Code, session `thesis pivot`)
**Date:** 2026-05-03
**Last action:** Pivoted the dissertation from EU-27 cross-national panel to an IE-focused firm × year design. Restructured the repo in place (Option 3 from the spec): all EU-scope data subdirs moved under `data/eu/`; 9 EU-scope scripts and 2 notebooks renamed with `eu_` prefix; `data/ie/{cro,lobbying_ie,dpc_foi,noyb_edpb,cso}/` and `outputs/ie/` scaffolded. Wrote new proposal `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md` and marked the 2026-04-07 EU-27 proposal SUPERSEDED. Filed PROCESS_LOG entry 27 (IE pivot decision) to the palace under `wing=asds_thesis, room=decisions`. Updated CLAUDE.md, README.md, REPRODUCE.md (Stages 9–11 added), DATA_SOURCES.md (new IE sources section), references.md (new lit). Staleness sweep clean.

**Next action (Day-1 of the IE pipeline):** **File the DPC FOI request.** This is the path-critical week-1 deliverable because DPC response timeline (4–8 weeks under the FOI Act 2014) is the binding constraint on whether the C-primary design (firm × year panel with conversion-ratio DV) is achievable or whether the design degrades to B-fallback (cross-firm correlations). Draft the FOI request asking for `(controller name, year, complaint count)` for the 13 EU-designated firms, 2018–2025. Submit via foi@dataprotection.ie. Save the request, the case reference number, and any acknowledgment to `data/ie/dpc_foi/`. Also start the parallel paths: scope `scripts/collect_ie_lobbying.py` (lobbying.ie public exports) and `scripts/collect_ie_cro_filings.py` (CRO API or document downloads).

**Resume command:**
```sh
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis && cat docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md | less
```

---

## What this project is now

- **Research question:** Does Big Tech's economic footprint in Ireland predict the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission?
- **Scope:** 13 EU-designated firms (DMA gatekeepers + DSA-only VLOPs), 2018–2025, firm × year unit. Ireland-only primary analysis; EU-27 enforcement landscape preserved as Chapter 1 backdrop.
- **Current stage:** Post-pivot. Repo restructured. Spec written and approved. New proposal drafted. PROCESS_LOG entry 27 filed. No IE data collected yet — pipeline build is the immediate next phase.
- **Deadline:** Dissertation deadline TBD.
- **Pointers:**
    - Design spec: [`docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`](docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md)
    - Transition plan: [`docs/superpowers/plans/2026-05-03-thesis-ie-pivot-transition.md`](docs/superpowers/plans/2026-05-03-thesis-ie-pivot-transition.md)
    - New proposal: [`proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`](proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md)
    - Pivot decision: [`PROCESS_LOG.md`](PROCESS_LOG.md) entry 27
    - Project conventions: [`CLAUDE.md`](CLAUDE.md)
    - Pipeline re-run: [`REPRODUCE.md`](REPRODUCE.md) — EU-27 stages 1–8 + new IE Stages 9–11
    - Data provenance: [`DATA_SOURCES.md`](DATA_SOURCES.md)
    - EU-27 results (kept as Chapter 1 backdrop): [`outputs/preliminary_ols.md`](outputs/preliminary_ols.md), [`notebooks/eu_02_ols.ipynb`](notebooks/eu_02_ols.ipynb)
    - Pre-pivot HANDOFF (snapshot): see git history `HANDOFF.md@c450956` for the 2026-04-22 seminar-day version

---

## Blockers

- **Stakeholder alignment.** Supervisor / committee not yet briefed on the pivot direction. Verbal seminar feedback referenced but not yet recorded in this repo. Recommend: brief supervisor before deep IE pipeline work to avoid building on a direction they don't endorse.
- **DPC FOI response time.** 4–8 week lead time. Until response received (or refused), DV4 (conversion ratio) is uncertain. C-primary design assumes FOI response is useful; B-fallback is the floor. Lock-in criterion: at 8 weeks post-FOI-filing with no useful response, formally degrade to B-fallback.

---

## Open questions (carry into supervisor conversation)

- [ ] **Title revision** — "Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion" is the working title; supervisor may have a preferred direction.
- [ ] **Comparison firm extension (spec §3 C-extension).** Add ~5 non-Big-Tech IE high-fines controllers as a robustness extension if FOI yields rich data and resources permit?
- [ ] **DPA discretion construct primary** — procedural is the spec default; supervisor may prefer substantive or strategic as Chapter 2 lead.
- [ ] **CRO data budget** — ~€260 for 13 firms × 8 years of filings. Approval needed before mass document pull.

---

## Next actions (Day-1 → Week-4 critical path)

Ordered by dependency. Steps 1–4 of the spec are now closed (this session). Steps 5–11 are the dissertation work; Day-1 → Week-4 below maps to the early portion of that work.

### Day-1 (next session)

1. **Brief supervisor on pivot.** Send the new proposal + spec link.
2. **Draft and file the DPC FOI request.** Target: `(controller name, year, complaint count)` for the 13 firms 2018–2025. Save to `data/ie/dpc_foi/`.

### Week-1 — kick off parallel data collection

3. **Scope `scripts/collect_ie_lobbying.py`.** Inspect lobbying.ie public exports format (CSV/JSON). Identify the 13 firms' registered names/IDs in the system. Decide aggregation rule (sum returns per period or per-period record).
4. **Scope `scripts/collect_ie_cro_filings.py`.** Inspect CRO API options vs. per-document downloads. Inventory which IE entities exist for each of the 13 firms (some have multiple; aggregation rule is "sum all IE entities under one parent" per spec §3 default).
5. **Pull CSO IE GNI* + sector employment series.** Save to `data/ie/cso/`.

### Week-2 — collectors run

6. **Build `scripts/collect_ie_cro_filings.py`** + run it. Cost: ~€260.
7. **Build `scripts/collect_ie_lobbying.py`** + run it. Cost: zero (public).

### Week-3 — second-line collectors

8. **Build `scripts/collect_ie_noyb_edpb.py`** for B-path complaint reconstruction.
9. **Assemble `scripts/assemble_ie_panel.py`** — first cut of the firm × year panel. Goal: 13 × 8 = 104 firm-year rows with all IVs populated.

### Week-4 — analysis kickoff

10. **First descriptive notebook** `notebooks/ie_01_descriptive.ipynb` — per-firm summary statistics; check for CRO-data gaps; verify the IE-presence-as-continuous operationalization (no structural zeros).
11. **First preliminary regression** `notebooks/ie_02_preliminary.ipynb` — pooled spec only with the available IVs; treat the FOI-dependent DV4 as missing pending FOI response.

### Post-Week-4 / dissertation arc

12. **FOI response handling.** When DPC responds: validate noyb/EDPB-register reconstruction against FOI counts; populate DV4; rerun analysis with full DV.
13. **Three-spec analysis** (pooled / firm-FE / RE) with PPML + WCB.
14. **Robustness ladder** per spec §5.
15. **Chapter drafts** per spec §10 success criteria.

### Housekeeping (low priority)

- Pre-pivot HANDOFF (the 2026-04-22 seminar-day version) is preserved in git at commit `c450956`. Future readers can `git show c450956:HANDOFF.md` if needed.
- The TR ODP XML at `data/eu/lobbying/_raw_history/ODP_20-04-2026.xml` still has its post-seminar parse-and-validate work pending (PROCESS_LOG entry 25). In the new design this becomes a robustness check rather than a critical-path item.

---

## Notes for the next reader

- **The pivot changes the unit of analysis but preserves the firm sample.** Same 13 EU-designated firms. What changed is geographic scope (EU-27 → IE) and unit (country-year → firm-year). The IE-focus is justified by the empirical regularity surfaced in the EU-27 work itself: IE+ES carry ~80% of fine value.
- **Cross-border OSS fines count toward the IE DV.** This is the whole point of the IE story; the DPC adjudicates as LSA for IE-headquartered firms operating EU-wide. Don't filter them out.
- **DV4 is the critical-path data dependency.** Everything else can be collected in 2–4 weeks; FOI is 4–8 weeks. File it Day-1.
- **Spec §9 has six open design questions** that don't block but should be resolved during implementation. Most consequential: stakeholder alignment.
```

- [ ] **Step 3: Verify the new HANDOFF**

```bash
head -20 HANDOFF.md
grep -c "IE pivot\|Ireland\|firm × year\|2026-05-03" HANDOFF.md
```

Expected: header reflects 2026-05-03 + post-pivot framing; grep returns multiple matches.

- [ ] **Step 4: Commit**

```bash
git add HANDOFF.md
git commit -m "$(cat <<'EOF'
thesis: post-pivot HANDOFF — Day-1 = file DPC FOI

Replaces the pre-seminar 2026-04-22 HANDOFF with the post-pivot
version. Day-1 next-action is filing the DPC FOI (path-critical).
Pre-pivot HANDOFF preserved in git history at c450956.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Task 7: Update REPRODUCE.md and DATA_SOURCES.md

**Files:**
- Modify: `REPRODUCE.md`
- Modify: `DATA_SOURCES.md`

- [ ] **Step 1: Read REPRODUCE.md to understand current Stage structure**

```bash
grep -n "^## Stage\|^# " REPRODUCE.md
```

Identify the existing stages (the spec mentions Stages 1–8 from the EU-27 work).

- [ ] **Step 2: Update existing REPRODUCE.md path references**

The Task-2 staleness sweep should have caught most of these, but REPRODUCE.md is the most path-dense doc. Re-grep specifically:

```bash
grep -n "data/lobbying\|data/enforcement\|data/orbis\|data/wgi\|data/manual\|data/_staging\|data/corporate_presence\|data/eurostat\|data/processed\|orbis_company_list\|assemble_panel\|collect_enforcement_tracker\|run_preliminary_ols\|build_pptx\|eda_timeseries_ie_split\|collect_lobbyfacts_history\|collect_transparency_register_history\|collect_dpa_resources\|01_eda.ipynb\|02_ols.ipynb" REPRODUCE.md
```

For each match, verify it was updated in Task 2; if any remain, update with `Edit`.

- [ ] **Step 3: Add Stages 9–11 to REPRODUCE.md**

Append to REPRODUCE.md (or insert after the existing final stage):

```markdown
---

## Stage 9 — IE pivot data collection (post-pivot, 2026-05-03)

The EU-27 stages above produce the Chapter 1 backdrop dataset and remain reproducible end-to-end. The IE pivot (PROCESS_LOG entry 27, design spec `docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`) adds a parallel firm × year data pipeline.

### 9.1 — DPC FOI (path-critical, Week-1)

**Inputs:** None (request originates here).
**Outputs:** `data/ie/dpc_foi/{request,acknowledgment,response,parsed.csv}`
**Procedure:**
1. Draft FOI letter requesting `(controller name, year, complaint count)` for the 13 firms 2018–2025.
2. Submit to foi@dataprotection.ie.
3. Save request + case reference.
4. On response: parse to `parsed.csv` with schema `firm_name | iso_year | complaint_count | data_source = "DPC_FOI"`.

### 9.2 — CRO filings (Week-2)

**Script:** `scripts/collect_ie_cro_filings.py`
**Source:** Companies Registration Office (cro.ie). Per-document fee ~€2.50.
**Outputs:** `data/ie/cro/{firm_slug}/{year}.pdf` + `data/ie/cro/extracted_metrics.csv`.
**Schema of extracted_metrics.csv:** `firm_name | iso_year | ie_entity_name | turnover_eur | avg_employees | filing_date | source_doc_path`.

### 9.3 — lobbying.ie returns (Week-2)

**Script:** `scripts/collect_ie_lobbying.py`
**Source:** lobbying.ie public CSV/JSON exports.
**Outputs:** `data/ie/lobbying_ie/raw/` + `data/ie/lobbying_ie/aggregated.csv`.
**Schema of aggregated.csv:** `firm_name | iso_period | returns_count | distinct_dpos_count | distinct_subjects_count`.

### 9.4 — noyb + EDPB OSS register (Week-3)

**Script:** `scripts/collect_ie_noyb_edpb.py`
**Sources:** noyb.eu/cases (NGO complaints tracker); EDPB one-stop-shop register.
**Outputs:** `data/ie/noyb_edpb/{noyb_cases.csv,edpb_oss.csv,reconstructed_complaints.csv}`.
**Schema of reconstructed_complaints.csv:** `firm_name | iso_year | complaint_count_noyb | complaint_count_edpb_oss | complaint_count_combined | data_source`.

### 9.5 — CSO IE GNI* (Week-1)

**Script:** ad-hoc download (not yet scripted; CSO publishes annual series).
**Outputs:** `data/ie/cso/gni_star.csv`.

---

## Stage 10 — IE panel assembly (post-pivot)

**Script:** `scripts/assemble_ie_panel.py`
**Inputs:** All Stage 9 outputs + `data/eu/orbis/...` (global firm size from Orbis carries over).
**Outputs:** `data/ie/ie_panel.csv` (target shape: 13 firms × 8 years = 104 rows).
**Schema:** see design spec §4 variable table.

### Aggregation rules
- Multiple IE entities per firm (e.g., Apple Sales International + Apple Operations International + Apple Distribution International) → sum.
- Successor entities (X Corp ← Twitter International Co; ByteDance IE entity restructure 2023) → trace and treat as continuous unless legal demerger.
- Genuine zero-years (firm without any IE entity in a given year) → coded as 0, flagged in column `ie_presence_zero_flag = True`.

---

## Stage 11 — IE analysis (post-pivot)

**Notebooks:**
- `notebooks/ie_01_descriptive.ipynb` — per-firm summary statistics, gap inventory, coverage check
- `notebooks/ie_02_preliminary.ipynb` — pooled spec only (pre-FOI-response)
- `notebooks/ie_03_panel_analysis.ipynb` — three specs (pooled / firm-FE / RE), PPML + wild-cluster bootstrap, robustness ladder
**Outputs:** `outputs/ie/{descriptive.md, preliminary.md, panel_analysis.md, figures/}`.
```

- [ ] **Step 4: Update DATA_SOURCES.md — update existing path references**

```bash
grep -n "data/lobbying\|data/enforcement\|data/orbis\|data/wgi\|data/manual\|data/_staging\|data/corporate_presence\|data/eurostat\|data/processed" DATA_SOURCES.md
```

For each match, update with `Edit`.

- [ ] **Step 5: Add IE-specific sources section to DATA_SOURCES.md**

Append:

```markdown
---

## IE-specific sources (post-pivot 2026-05-03)

| Source | URL / Access | What It Provides | Used For |
|--------|-------------|------------------|----------|
| Companies Registration Office (CRO) | cro.ie | IE-domiciled entity annual filings (turnover, employment, directors) | IV1 (IE receipts), IV3 (IE employment) |
| lobbying.ie | lobbying.ie | Lobbying returns by firm × period (3 returns/year) — *no monetary spend figures published* | IV4 (lobbying activity), IV5 (lobbying reach) |
| Irish Data Protection Commission (DPC) — FOI | foi@dataprotection.ie | Per-controller complaint counts (FOI Act 2014 request) | DV4 (conversion ratio) — path-critical |
| noyb.eu/cases | noyb.eu | NGO complaints tracker (Schrems-led; Meta/Google/Apple primary targets) | DV4 fallback (Path B reconstruction) |
| EDPB one-stop-shop register | edpb.europa.eu | Cross-border GDPR cases by LSA + controller | DV4 fallback (Path B reconstruction) |
| Central Statistics Office (CSO) Ireland | cso.ie | IE GNI* (modified GNI), IE GDP, sector employment | IV2 (relative footprint denominator) |

### Provenance notes
- **lobbying.ie returns**: data is qualitative (who, what, whom) — no spend figures. IE-specific monetary lobbying spend does not exist as a public dataset; the spec's IV4/IV5 measure activity volume and reach as parallel measures. EU TR / LobbyFacts spend (IV6, carry-over from `data/eu/lobbying/`) is the robustness check.
- **DPC FOI dependency**: DV4 (conversion ratio) requires FOI-released per-controller complaint counts. Lock-in criterion: at 8 weeks post-FOI-filing with no useful response, design degrades from C-primary to B-fallback. Track FOI status in `data/ie/dpc_foi/`.
- **CRO costs**: ~€2.50 per document × 13 firms × ~8 years × ~1.5 entities/firm avg ≈ €390 max; budgeted ~€260 estimate per spec §9.
- **CSO GNI* over headline GDP**: IE headline GDP is inflated by IP-asset relocations and aircraft-leasing balance-sheet effects from multinationals. CSO publishes "modified GNI" (GNI*) as the recommended denominator for analyses involving multinational receipts.
```

- [ ] **Step 6: Verify both files**

```bash
grep -c "Stage 9\|Stage 10\|Stage 11" REPRODUCE.md
grep -c "lobbying.ie\|CRO\|noyb\|GNI\*" DATA_SOURCES.md
```

Both expected non-zero.

- [ ] **Step 7: Commit**

```bash
git add REPRODUCE.md DATA_SOURCES.md
git commit -m "$(cat <<'EOF'
thesis: REPRODUCE Stages 9-11 + DATA_SOURCES IE section

REPRODUCE.md adds Stages 9 (IE collection: FOI, CRO, lobbying.ie,
noyb/EDPB, CSO), 10 (IE panel assembly), 11 (IE analysis).
DATA_SOURCES.md adds IE-specific sources table and provenance
notes. Existing EU-27 stages and sources updated for post-rename
paths.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Task 8: Update references.md

**Files:**
- Modify: `references.md`

- [ ] **Step 1: Read current references.md**

```bash
wc -l references.md
head -30 references.md
```

The existing file (per PROCESS_LOG entry 26) has 10 cited works with DOIs / SSRN / preprint links + slide-by-slide cross-reference table.

- [ ] **Step 2: Append IE-pivot literature**

Add a new section to references.md (preserving the existing 10 EU-27-talk references intact). Insert before any closing footer/cross-reference table:

```markdown
---

## IE pivot — additional references (post-pivot 2026-05-03)

The following works are added to the literature base for the IE-focused dissertation. The 10 references above (Stigler, Dal Bó, Culpepper, Culpepper-Reinke, Dür-Marshall-Bernhagen, Culpepper-Thelen, Lee-Liang, Chen-Roth, Cohn-Liu-Wardlaw, MacKinnon-Webb) are retained; Stigler / Culpepper / Dür-Marshall-Bernhagen carry over directly into the IE design.

### Regulatory capture and discretion (new core)

- **Carpenter, D. & Moss, D. A. (eds.) (2014).** *Preventing Regulatory Capture: Special Interest Influence and How to Limit It.* Cambridge University Press. — Definitive contemporary treatment; distinguishes material from cultural capture.
- **Bamberger, K. A. & Mulligan, D. K. (2015).** *Privacy on the Ground: Driving Corporate Behavior in the United States and Europe.* MIT Press. — Closest US precedent for the IE/DPC question; agency-firm interaction in privacy enforcement.
- **Wilson, J. Q. (1980).** *The Politics of Regulation.* Basic Books. — Classic typology of regulatory politics; foundational for capture-vs-capacity framing.
- **Croley, S. P. (2008).** *Regulation and Public Interests: The Possibility of Good Regulatory Government.* Princeton University Press. — Counter-capture argument; relevant for H2 (capacity-not-capture) framing.
- **Kwak, J. (2014).** "Cultural Capture and the Financial Crisis," in Carpenter & Moss (eds.) *Preventing Regulatory Capture*, ch. 4. — Cultural capture mechanism relevant to DPC's professional-network embeddedness with regulated firms.

### Privacy / data protection enforcement (new core)

- **Lynskey, O. (2014).** "Deconstructing Data Protection: The 'Added-Value' of a Right to Data Protection in the EU Legal Order." *International and Comparative Law Quarterly*, 63(3): 569–597. — DPC-specific scholarship; foundational for the EU data-protection enforcement architecture.
- **Veale, M. & Borgesius, F. Z. (2021).** "Demystifying the Draft EU Artificial Intelligence Act." *Computer Law Review International*, 22(4): 97–112. — GDPR enforcement architecture context.
- **Bennett, C. J. & Raab, C. D. (2006).** *The Governance of Privacy: Policy Instruments in Global Perspective.* MIT Press. — DPA institutional design; comparative governance context.
- **Mantelero, A. (2017).** "Regulating Big Data: The Guidelines of the Council of Europe in the Context of the European Data Protection Framework." *Computer Law & Security Review*, 33(5): 584–602. — DPA discretion in algorithmic enforcement.

### Primary-source critical material (new core)

- **Irish Council for Civil Liberties (ICCL) (2020–2024).** Various reports on DPC enforcement pace, including: ICCL (2021) *Europe's enforcement paralysis: ICCL's 2021 report on the enforcement capacity of data protection authorities*; ICCL (2023) *2 Years of GDPR: A Report from the Front Lines of GDPR Enforcement*. — Aggressive empirical critiques of DPC enforcement pace; primary source material.
- **noyb / Schrems litigation** — Case law as evidence of DPC discretion. See particularly: *Schrems v Data Protection Commissioner* (Schrems I, C-362/14, 2015); *Data Protection Commissioner v Facebook Ireland and Schrems* (Schrems II, C-311/18, 2020); ongoing noyb-driven complaints against Meta, Google, Apple via noyb.eu/cases.

### Methodological references (new core for IE design)

- **Cameron, A. C., Gelbach, J. B. & Miller, D. L. (2008).** "Bootstrap-Based Improvements for Inference with Clustered Errors." *Review of Economics and Statistics*, 90(3): 414–427. — Wild-cluster bootstrap derivation; foundational for the small-N=13 inference regime.
- **MacKinnon, J. G. & Webb, M. D. (2018).** Already cited (carry-over) — wild-cluster bootstrap in the small-cluster regime.
- **Hausman, J. A. (1978).** "Specification Tests in Econometrics." *Econometrica*, 46(6): 1251–1271. — Classical reference for FE-vs-RE choice.
- **Cameron, A. C. & Trivedi, P. K. (2013).** *Regression Analysis of Count Data*, 2nd ed. Cambridge University Press. — PPML and negative binomial reference.
```

- [ ] **Step 3: Verify**

```bash
grep -c "Carpenter\|Bamberger\|Lynskey\|ICCL\|Wilson\|Croley\|Kwak\|Mantelero\|Hausman\|Cameron" references.md
```

Expected: 10+ matches (each new entry).

- [ ] **Step 4: Commit**

```bash
git add references.md
git commit -m "$(cat <<'EOF'
thesis: references.md — add IE pivot literature

Adds the regulatory-capture-and-discretion, privacy-enforcement,
primary-critical-source, and methodological literature that
informs the IE pivot Chapter 2 lit review. EU-27 talk references
preserved unchanged; Stigler / Culpepper / Dür-Marshall-Bernhagen
carry over directly into the IE design.

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
EOF
)"
```

---

## Final verification

- [ ] **Step 1: Verify all eight commits landed cleanly**

```bash
git log --oneline -10
```

Expected: 8 commits from this plan plus prior history.
- Task 1 — restructure (eu_/ie_ namespacing)
- Task 2 — staleness sweep
- Task 3 — new proposal + SUPERSEDED header
- Task 4 — PROCESS_LOG entry 27
- Task 5 — CLAUDE.md + README.md
- Task 6 — HANDOFF.md
- Task 7 — REPRODUCE.md + DATA_SOURCES.md
- Task 8 — references.md

Verify each commit message matches its task.

- [ ] **Step 2: Verify clean working tree**

```bash
git status
```

Expected: clean.

- [ ] **Step 3: Verify spec success criteria for transition session**

Cross-check against spec §10 transition-session success criteria:

- [x] This spec is committed to git → check via `git log --oneline | grep "spec\|Spec"`
- [x] Repo restructure is complete and tested → check via `ls data/eu/ data/ie/`
- [x] New proposal is drafted and committed → check via `ls proposals/`
- [x] PROCESS_LOG entry 27 is filed → check via `grep "^### 27" PROCESS_LOG.md`
- [x] All top-level docs reflect the pivot → check via `grep "IE pivot\|2026-05-03" CLAUDE.md README.md HANDOFF.md REPRODUCE.md DATA_SOURCES.md references.md`
- [x] HANDOFF.md gives a future session a clean Day-1 task list → manual read

- [ ] **Step 4: Push (only with explicit approval)**

Per Sarah's git safety conventions, do NOT push automatically. Ask:

> "Eight commits ready locally. Push to origin/main now, or hold until you've reviewed?"

Only `git push origin main` if Sarah confirms.

---

## Self-review notes (from plan author)

- All 8 tasks are sequential by dependency. Don't reorder.
- Task 2 (staleness sweep) is the most error-prone — the grep patterns must match the rename map exactly. The redundant `grep ... | --include` check in Step 5 of Task 2 is the safety net.
- The MemPalace filing in Task 4 Step 6 is the only step that depends on a network MCP call. If MemPalace is unavailable, save the intended call to `mempalace_recovery.md` per CLAUDE.md convention and replay later.
- The new proposal in Task 3 Step 2 is the longest writing task (~1500–2000 words). Don't try to combine with other tasks in a single message.
- Final push (Task verification Step 4) is gated on explicit Sarah approval per repo convention.
