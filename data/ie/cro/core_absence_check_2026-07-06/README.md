# CORE register-absence check — Snap / Alibaba (+ LinkedIn positive control)

**Date:** 2026-07-06 (session `thesis_adversarial-review`)
**Purpose:** upgrade the evidence class behind the Snap/Alibaba footprint zeros from
"absent from the 2026-07-02 Orbis edition" (a commercial database with demonstrated
coverage holes — LinkedIn `IE477441`) to "absent from the statutory register".
Feeds the pending encoding decision (peer review 2026-07-06 Major 10 / quick-win #7):
whether snap/alibaba iv1/iv3 should be coded as register-verified observed zeros
(sensitivity rung R10) rather than NaN.

## Method

Companies Registration Office public search (CORE, https://core.cro.ie/search),
queried via the site's own backend (`POST /api/entity/search`,
`registeredNameSearchType: 3` = "Contains word") on 2026-07-06. Search covers both
the Companies Register and the Business Names Register. Terms:
`snap`, `snapchat`, `alibaba`, `aliexpress`, `taobao`, `tmall`, `cainiao`,
`alipay`, `linkedin`. Full raw responses in `core_search_results.json`;
full entity-detail records for the two candidate hits in `core_entity_details.json`.

## Results

| Term | Hits | Group-affiliated entities |
|---|---|---|
| snap | 118 | **None identified** (see SNAP TECHNOLOGY LIMITED below) |
| snapchat | 0 | — |
| alibaba | 8 | **1, post-window**: ALIBABA CLOUD (IRELAND) LIMITED |
| aliexpress | 1 | None (ALIEXPRESS LIMITED 592707: dissolved 2016; registered same day / consecutive number with the unrelated ALIBABA DISCOUNT STORE LIMITED 592708 — local filer, not Alibaba Group) |
| taobao / tmall / cainiao / alipay | 0 each | — |
| linkedin | 7 | LinkedIn Ireland Unlimited Company + 2 (control — see below) |

### Snap Inc. — no Irish entity found

All 118 `snap` hits are unrelated (printing franchises, photo booths, Snap-on
tools, etc.). The single candidate-pattern name, **SNAP TECHNOLOGY LIMITED**
(715410, registered 2022-03-15, Matheson-administered per registered email),
has **no identified connection to Snap Inc.**: Snap Inc.'s 10-K Exhibit 21 lists
no Irish subsidiary (EU entities: Snap Group SAS FR, Snap Camera GmbH DE — see
`data/eu/corporate_presence/sec_exhibit21_eu_subsidiaries.csv`); the name does
not match Snap Inc.'s subsidiary naming convention (Snap Group / Snap Camera /
Snap Digital); news search surfaces no Snap Inc. Irish incorporation; and the
Irish Times (2017-01) reported Snap choosing **London over Dublin** for its
international HQ
(https://www.irishtimes.com/business/technology/snapchat-opts-for-london-over-dublin-for-international-hq-1.2931455).
Residual uncertainty: 715410's ownership is not affirmatively identified from
free sources (directors require a paid CRO document). Even under the worst case,
a 2022-03 incorporation carries no turnover for 2018–2021 and no Orbis-recorded
turnover at the 2026-07-02 census.

### Alibaba Group — no Irish entity during the panel window; one incorporated after it

**ALIBABA CLOUD (IRELAND) LIMITED** (819445, LTD, registered **2026-06-24** —
twelve days before this check; registered office 2 Dublin Landings, North Wall
Quay, D01 V4A3) is by name an Alibaba Group (Alibaba Cloud/Aliyun) entity. It
post-dates the 2018–2025 panel window and the 2026-07-02 Orbis census, so it
does not affect any panel value — but it is substantively notable for the
discussion chapter (a non-IE-LSA contrast firm onshoring an Irish entity
immediately after the study window) and will matter for any window extension.
All other `alibaba` hits are unrelated local businesses.

### LinkedIn — positive control PASSED

**LinkedIn Ireland Unlimited Company, 477441, status Normal, registered
2009-11-11** — alive in the statutory register while absent from the 2026-07-02
Orbis edition. Number matches the panel's `IE477441` exactly. Also live:
LinkedIn Technology Unlimited Company (477442). This register-proves that
Orbis-absence ≠ real absence (the reason this check was required), validates
the search method, and gives the CRO company number for the LinkedIn gap-fill
recommended by peer-review Moderate 24 (CRO-filed accounts under 477441).

## Interpretation for the encoding decision

Snap and Alibaba's zero IE footprint over 2018–2025 is now **register-verified**,
not merely Orbis-inferred — the same evidential class as the lobbying.ie
observed zeros. This satisfies the precondition for coding
`iv1 = 0 / iv3 = 0` with `iv_source = confirmed_absent_core_2026-07-06`
as a labelled sensitivity (R10). The decision to run/promote that encoding is
logged separately in PROCESS_LOG when taken.
