# Legal landing-pages evidence-freeze archive — manifest (2026-07-29)

**What:** local archival copies of the cited legal/official landing pages (PROCESS_LOG entry 58.2's
recorded limitation: "no local archival copies were made") plus the fiscal per-edition PDFs behind the
two §1 umbrella entries (DoF Fiscal Monitors Dec 2018–Dec 2025; Revenue CT papers 2019–2026).
Closes HANDOFF item 3 ("Remaining archival (small)"), extensions included.

**Where:** `data/ie/legal_pages_archive_2026-07-29/` — git-ignored (repo-root `.gitignore`), on-disk only,
same convention as the 2026-07-27 EDPB archive. This manifest is the tracked record.

**Method:** direct `curl --compressed` fetches (2026-07-29) for 19 documents; the four EUR-Lex pages
return HTTP 202 (JS anti-bot challenge) to curl and were captured 2026-07-29 via a Playwright-driven
browser as post-JS rendered DOM (`document.documentElement.outerHTML`, UTF-8, doctype prepended).
The two ECLI URLs resolve server-side (URL unchanged; content = the CELEX view noted below).
The COM(2024) 357 PDF rendition is not separately archived (blocked endpoint); the full-text HTML
rendition stands in for it. Raw fetch telemetry: `_fetch_log.tsv` inside the archive directory.

| file | source URL | bytes | sha256 | method | content verification |
|---|---|---|---|---|---|
| dof_fiscal_monitor_dec2018.pdf | https://assets.gov.ie/static/documents/fiscal-monitor-end-december-2018.pdf | 1,455,808 | 54ae73512024440c45c18d82ab5837102030370bcdab09e82cf3f4ab9fcd6524 | curl --compressed | %PDF header verified |
| dof_fiscal_monitor_dec2019.pdf | https://assets.gov.ie/static/documents/fiscal-monitor-december-2019.pdf | 830,484 | acf4e429c9498a869be69286687a694aa98ea9f26e4cf0aa216f5f3708693973 | curl --compressed | %PDF header verified |
| dof_fiscal_monitor_dec2020.pdf | https://assets.gov.ie/static/documents/fiscal-monitor-december-2020.pdf | 1,224,410 | d46c360dc03e00908537b181718c22486062ec9ec61b483b299f5f34314a14c1 | curl --compressed | %PDF header verified |
| dof_fiscal_monitor_dec2021.pdf | https://assets.gov.ie/static/documents/fiscal-monitor-december-2021.pdf | 1,567,133 | 63202465a571d70cff10bfd7a5a0460ad961b213e568665f845037f37991d230 | curl --compressed | %PDF header verified |
| dof_fiscal_monitor_dec2022.pdf | https://assets.gov.ie/static/documents/fiscal-monitor-december-2022.pdf | 1,654,696 | fdb8414895b28c5dfb538ca6dcca4181ae17656b8455dcacd76a41a7c98d6b19 | curl --compressed | %PDF header verified |
| dof_fiscal_monitor_dec2023.pdf | https://assets.gov.ie/280306/69ed97e6-f04d-419d-a77a-97388374624f.pdf | 1,806,178 | 4c1a45d6026af2352f5bd3af3d5519bab41be3d7d07849f757ae02c36e5567ee | curl --compressed | %PDF header verified |
| dof_fiscal_monitor_dec2024.pdf | https://assets.gov.ie/static/documents/fiscal-monitor-december-2024.pdf | 1,566,162 | b2217e44aeddf8d0c8e891ce6aebeb30a130aaa064ae48baaaf05b6aa44927e7 | curl --compressed | %PDF header verified |
| dof_fiscal_monitor_dec2025.pdf | https://assets.gov.ie/static/documents/d3608c6a/December_2025_fiscal_monitor.pdf | 1,836,055 | c40a9c017df4cfb107105771e798d553a30b5579852d8290c0b05e4bbfec622c | curl --compressed | %PDF header verified |
| edpb_ubd_01-2023.pdf | https://www.edpb.europa.eu/system/files/documents/2023-12/edpb_urgentbindingdecision_202301_no_metaplatformsireland_en_0.pdf | 1,224,016 | 17884d7134b2dd5ffa99ad918c0fb7aa5c1258f83c162b4d61553118e6f7eefe | curl --compressed | %PDF header; 1.2 MB decision document |
| edpb_ubd_01-2023_landing.html | https://www.edpb.europa.eu/documents/edpb-binding-decisions/urgent-binding-decision-012023-requested-by-the-norwegian-sa-for_en | 46,386 | facb5194146cbfd69ef97b2d723089c09af5c7806f6981c471566eda26506c35 | curl --compressed | "Urgent Binding Decision" present |
| eurlex_com2024-357_fulltext.html | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:52024DC0357 | 295,401 | a9bdf846fcaf447c584edca0ad56954b20cb843c3148c00b06193f346cf74a77 | browser (post-JS DOM) | "Second Report on the application" present (x3) |
| eurlex_com2024-357_landing.html | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52024DC0357 | 446,174 | 4c64b6ee22d5f8e85920a666bc309f01aea897349a37822a0fbb9bef86b65230 | browser (post-JS DOM) | "Second Report" present (x6; hidden #englishTitle element) |
| oic_ms_x_OIC-148534-B8S7P2.html | https://oic.ie/en/ombudsman-decision/d9f57-ms-x-and-data-protection-commissioner/ | 65,547 | 54e6f3d087eed001e9de490aa4c816b7239bd36e0e37e9837dfc4d8dc6f1e195 | curl --compressed | "OIC-148534-B8S7P2" present |
| revenue_ct_analysis_2019.pdf | https://www.revenue.ie/ga/corporate/documents/research/ct-analysis-2019.pdf | 979,135 | e954442b722a9494af7ff5d4a7645a78bfe626763cfaece931a7b95276732ad6 | curl --compressed | %PDF header verified |
| revenue_ct_analysis_2020.pdf | https://www.revenue.ie/en/corporate/documents/research/ct-analysis-2020.pdf | 1,067,182 | 7c525486faf995c6f5c0745eeddee6af61032431a2b57f2d72d65915e299cdc5 | curl --compressed | %PDF header verified |
| revenue_ct_analysis_2021.pdf | https://www.revenue.ie/en/corporate/documents/research/ct-analysis-2021.pdf | 996,640 | 8280d9bcd46bdafffba9f6447d2d2728eb984146c6a03c7f374fb8c8423b57c7 | curl --compressed | %PDF header verified |
| revenue_ct_analysis_2022.pdf | https://www.revenue.ie/en/corporate/documents/research/ct-analysis-2022.pdf | 905,756 | 613972d8074e5602625a10f765dac5c3acda2f4fdcbc2e0eb9b4d1f97ba864f0 | curl --compressed | %PDF header verified |
| revenue_ct_analysis_2023.pdf | https://www.revenue.ie/en/corporate/documents/research/ct-analysis-2023.pdf | 1,516,398 | acaa081c594ad46f0f07decd3055fc18635e07805436198fa641c52c170f43ec | curl --compressed | %PDF header verified |
| revenue_ct_analysis_2024.pdf | https://www.revenue.ie/en/corporate/documents/research/ct-analysis-2024.pdf | 1,663,202 | 209487cf857498adaec1d2e24d1246548a076a9cfa8389c3bbefa1e1257cbf31 | curl --compressed | %PDF header verified |
| revenue_ct_analysis_2025.pdf | https://www.revenue.ie/en/corporate/documents/research/ct-analysis-2025.pdf | 1,399,046 | 8d6891a2fed58cbb9ac7027ef2951ebea3578ceac82716f3f352b699cebaa127 | curl --compressed | %PDF header verified |
| revenue_ct_analysis_2026.pdf | https://www.revenue.ie/en/corporate/documents/research/ct-analysis-2026.pdf | 1,546,318 | fd0a0b429748bef94f2169d961f6ffead01f93193ed5b9845bfcee2ccf55507d | curl --compressed | %PDF header verified |
| schrems_II_C-311-18_ECLI-EU-C-2020-559.html | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=ecli:ECLI:EU:C:2020:559 | 501,154 | 42f7d9cca85c6dd1e28ae69fa87d670abd0b5dff44bb432dd4bdca3d189723ff | browser (post-JS DOM) | "C-311/18" (x4) + "ECLI:EU:C:2020:559" (x10); served as CELEX 62018CJ0311 |
| schrems_I_C-362-14_ECLI-EU-C-2015-650.html | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=ecli:ECLI:EU:C:2015:650 | 350,820 | 9cdc533f2d3db87217483f6511e4c7e1b132990ba1c9e97a5bca53169dd8076f | browser (post-JS DOM) | "C-362/14" (x4) + "ECLI:EU:C:2015:650" (x9); served as CELEX 62014CJ0362 |

**Scope note:** the Fiscal Council papers, Apple-escrow notes and CURIA press release listed in the
references file's 2026-07-21 fiscal-dependence block were verification context, not cited entries,
and are not archived here.
