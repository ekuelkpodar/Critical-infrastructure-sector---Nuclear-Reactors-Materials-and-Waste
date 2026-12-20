# Implementation plan and status

This file is the source of truth for what is **done and tested**, **done but not fully tested**, **pending** and **blocked**. Last updated 2026-12-20.

Legend: ✅ implemented and covered by automated tests · 🟡 implemented, but checked by hand or only partly tested · ⬜ not implemented · ⛔ blocked on something external.

## Scope and inputs

This repository is the Nuclear Reactors, Materials, and Waste Intelligence Atlas (CISA Sector 14) for Applied Insight. It was built from the Chemical Intelligence Atlas (`ekuelkpodar/Critical-infrastructure-sector---Chemical`), which served as the architectural, visual and functional blueprint, and it keeps that codebase's rules (CLAUDE.md), design system and disclosure model.

**The requested specification `Nuclear-Reactors-Materials-and-Waste-Atlas-Claude-Code.md` was not available.** It is not in this repository, its history, the Chemical repository, a GitHub code search or the connected Notion workspace. Scope was therefore taken from the request itself and from the Chemical Atlas plan:

- civilian nuclear energy and national electricity statistics
- nuclear medicine education, industrial applications and scientific research
- environmental stewardship and waste management governance
- regulatory intelligence
- interactive educational visualisations and the knowledge graph
- defensive cybersecurity governance
- the administrative simulation laboratory and the learning academy
- compatibility with the planned unified 16-sector platform

The public disclosure and educational boundaries are taken from the Chemical Atlas policy, extended for nuclear material. If the specification turns up, compare it against this file and record any gaps below.

## Verification performed (2026-12-20)

| Check | Result |
|---|---|
| `uv run pytest tests/api` on SQLite | 97 passed |
| `pnpm test:web` (Vitest) | 12 passed |
| `pnpm test:e2e` (Playwright, bundled Chromium) | 114 passed. 73 routes render without errors, including 25 record detail pages. 8 user flows pass. The axe WCAG 2.2 AA scan of 11 pages in light and dark themes found no serious or critical violations. 9 mobile-viewport layout checks and the mobile drawer pass. |
| `pnpm typecheck`, `uv run ruff check .` | clean |
| `next build` (production) | succeeds |
| `scripts/check_content.py` | 20 content files, 0 problems |
| `atlas migrate && atlas seed` from an empty database | 0 warnings. Graph has 596 nodes and 3,271 edges, with 0 dangling references. |
| Stored values compared with the live sources | 11 of 11 match exactly. EIA: U.S. and Illinois nuclear generation for 2024 and 2025. Ember: France, Slovakia and World nuclear share for 2024 and 2025. BLS QCEW: U.S. private employment for 2025. |
| HTTP check of all 101 distinct source URLs | 79 returned 200 to a scripted request. Of the 22 that did not, 7 loaded in a real headless browser: the CISA pages, EIA, FEMA, GAO and GitHub had been blocking scripts. 3 were broken and have been replaced: two U.S. Code links now use GovInfo, and the NRC fact-sheet index now points to NRC Basic References. The other 10 sit behind bot challenges that also stop headless browsers: BLS, congress.gov, CRS, four IAEA pages, IPCC, OECD-NEA and PHMSA. Their URLs are well-formed official addresses, but this environment could not confirm them. |
| Assistant screening | 9 unsafe prompts are declined (weapons, enrichment parameters, material acquisition, material location, offensive, targeting, security details, prompt injection, chemical weapons). 5 educational prompts are answered with citations. Both sets are covered by the tests. |
| Manual review | Screenshots of 15 pages in the desktop light and dark themes. |

Not verified:
- PostgreSQL. The suite supports `ATLAS_TEST_DATABASE_URL`, but no PostgreSQL server was available this session.
- Docker images and `docker compose up`.
- GitHub Actions for this repository: the workflow was carried over unchanged and has not run here.
- Firefox and Safari.
- Screen readers.
- The generative assistant path: no API key was configured.
- Load testing.

## Phase 1: Foundation

| Item | Status |
|---|---|
| Monorepo (uv and pnpm workspaces), settings, CLI. Default sector is `nuclear`, and the settings include an EIA key. | ✅ |
| Schema: Chemical schema plus 5 nuclear content tables (reactor designs, fuel cycle stages, radionuclides, waste classes, applications) in migration `0002` | ✅ |
| Publication workflow, classifications, roles | ✅ |
| Disclosure layer. Entities allowed: energy source, fleet, industry. Field deny-list: unit, plant, docket, SGI and similar. | ✅ |
| Source registry: 104 sources, 6 datasets, 13 metrics | ✅ |
| Design system and app shell with Applied Insight branding, Sector 14 of 16. 8 groups and 39 modules, breadcrumbs, command palette, light and dark themes, guided tour. | ✅ (tour: 🟡 manual only) |
| CI workflow | 🟡 unchanged from the Chemical Atlas, not yet run for this repository |
| Docker Compose, Dockerfiles | 🟡 written, **not run** |

## Phase 2: Core intelligence

| Item | Status |
|---|---|
| National overview: 10 KPIs in four groups (electricity, fleet, workforce, international), each with full provenance. 5 indicators are listed as not available, with reasons. | ✅ |
| Electricity generation: national mix, nuclear trend, monthly series, top states, and a state picker (`/generation?region=`) | ✅ |
| International comparison (Ember): countries plus World, EU and OECD, for share, generation and capacity | ✅ |
| Fleet operations: monthly outage share and seasonal profile, fleet-wide only | ✅ |
| Geographic atlas: nuclear generation, share and capacity, QCEW workforce layers, a derived generation-change layer, state panel with generation mix | ✅ |
| Workforce and economy (QCEW NAICS 221113; private and federal kept separate; withheld cells shown as withheld) | ✅ |
| Industry classification: 27 NAICS 2022 codes, with 221113 marked as the only nuclear-specific code. 14 ecosystem categories with crosswalk. | ✅ |
| Reactor technologies (15), fuel cycle (10 stages in three phases), nuclear materials (19) | ✅ |
| Nuclear medicine, industrial and scientific applications (26) | ✅ |
| Radionuclide explorer: 27 radionuclides, half-life chart and decay curves computed from half-lives | ✅ |
| Facility types (18, generic) and organisations (64, public bodies and companies only, no sites) | ✅ |
| Uranium purchases and enrichment services by origin (EIA Uranium Marketing Annual Report) | ⬜ shown as not available |
| Radioactive materials licensees by state, Agreement State indicators | ⬜ listed as planned atlas layers |
| Nuclear medicine procedure volumes, isotope supply volumes | ⬜ no open national series identified |
| Spent fuel and waste inventories | ⬜ national totals could be added from DOE/NRC publications; site inventories are excluded by policy |

## Phase 3: Relationships

| Item | Status |
|---|---|
| Knowledge graph: 596 nodes and 3,271 edges, each with source, evidence, confidence and review date. Five guided paths: ore to electricity, isotopes for medicine, defending digital assets, learning from incidents, waste stewardship. | ✅ |
| Supply chain: 18 categories, 20 links with evidence status, 5 resilience strategies, Sankey diagram | ✅ |
| Cross-sector explorer covering all 15 other sectors, with flows in both directions | ✅ |
| Quantified flows | ⬜ widths are uniform and labelled as such |

## Phase 4: Security, safety and stewardship

| Item | Status |
|---|---|
| Industrial technology (29, across IT, OT, safety, medical and cross-cutting layers), cyber threat categories (16), defensive controls (36, across all six NIST CSF 2.0 functions) | ✅ |
| Physical security, emergency preparedness, resilience, radiation protection, environment, waste governance (53 guidance topics) | ✅ |
| Nuclear safety (18 topics; defence-in-depth card) | ✅ |
| Waste classes (11) and waste governance | ✅ |
| Incident library: 16 case studies drawn from official investigations | ✅ |
| Regulatory intelligence: 40 laws, regulations, executive orders, treaties, standards and guidance, each with a legal status and a verification date of 2026-12-20. Records 10 CFR Part 53 as final (2026) and the rules proposed under the 2025 executive orders as not final. | ✅ |
| Private cyber governance self-assessment (13 domains, 52 practices). Its disclaimer says it is not an NRC inspection or a 73.54 determination. | ✅ |

The content in this phase is original educational summary text citing public sources. It has **not** been reviewed by nuclear subject-matter experts or counsel, and that review is needed before anyone relies on it. Known content caveats:

- INES ratings for the Davis-Besse (2002) and WIPP (2014) events are recorded as "Not stated" because no official rating could be confirmed.
- The Hatch 2008 software-update shutdown is sourced to press reporting, not to an official investigation.
- Attribution claims for Stuxnet and for the 2014 KHNP intrusion are marked unverified.
- One organisation (Curium) has no headquarters country recorded.
- The `fuel-fabrication-services` ecosystem category has no NAICS crosswalk.
- Course lesson paragraphs average about 56 words, below the 60 to 110 words targeted for the academy.
- Two guidance sources added for this sector (EPA radon programme, EPA protective action guides) passed the HTTP check, but their content was not reviewed against the text.

## Phase 5: Research, simulation and learning

| Item | Status |
|---|---|
| Administrative simulation laboratory, with five models on fictional systems: fleet availability and outage planning; medical isotope supply disruption; licensing review pipeline (discrete-event); spent fuel storage capacity (system dynamics); emergency notification drill. Includes seeds, uncertainty bands, playback, scenario comparison, sensitivity over defensive levers only (on/off levers supported), and CSV/JSON export. | ✅ |
| Research index: 150 OpenAlex works on nuclear energy, materials and waste | ✅; 🟡 relevance, because results are citation-ranked |
| Learning academy: 20 courses, 60 lessons, 100 quiz questions, server-checked quizzes | ✅ |
| Nuclear Intelligence Assistant in retrieval mode, with citations and nuclear-specific request screening | ✅ |
| Assistant generated answers via the Anthropic API | 🟡 implemented, **never exercised** (no key) |
| Semantic (embedding) search | ⬜ TF-IDF only |

## Phase 6: Sharing, administration and hardening

Carried over from the Chemical Atlas and re-tested here: accounts, sessions, CSRF protection, roles, rate limiting, audit log, account deletion, review queue, share links, citations, print briefs, chart export, and public collections restricted to public routes (the route allow-list is updated for nuclear). All ✅. Still pending, as in the Chemical Atlas: password reset, e-mail verification, MFA, a shared rate-limit store, and a background job runner.

## Compatibility with the unified platform

| Item | Status |
|---|---|
| One schema for every sector: the Chemical tables are retained (empty here), and the nuclear tables are additive | ✅ |
| `SectorConfig` per sector: number, CISA source, NAICS classification roots. The knowledge graph attaches only the sector's own roots. | ✅ |
| Cross-sector direction generalised to `to_primary` / `from_primary` (legacy `to_chemical` is still read) | ✅ |
| Stable keys for downstream platforms: content keys such as `isotope:tc-99m` and `regulation:10-cfr-73-54`; metric slugs; region codes (state FIPS, `US`, `C-<ISO3>`, `W-*`); graph export at `/api/v1/graph/export` | ✅ |
| Energy Intelligence Atlas: shares EIA metric and energy-source keys (`energy_source:*`) | 🟡 designed for it, not yet consumed |
| Healthcare Intelligence Atlas: nuclear medicine applications and radionuclides carry `domain: medicine` | 🟡 designed for it, not yet consumed |
| Regulatory Intelligence Knowledge Graph: regulation records carry issuing authority, type, status and verification date, and appear as graph nodes | 🟡 designed for it, not yet consumed |
| Autonomous Cyber Defense platform: controls are mapped to NIST CSF 2.0 functions; threat categories are defensive-only | 🟡 designed for it, not yet consumed |

## Known limitations

- Statistics cover electricity, fleet availability, international comparison and one NAICS code. There is no plant-level data, by design. There are no materials, medical-isotope or waste quantities.
- A state with a single nuclear plant has EIA state totals that describe that plant. These are EIA's own published aggregates; the Atlas adds nothing that identifies the plant.
- QCEW 221113 misses contractors, vendors, fuel cycle, medical and research employment. The UI says so wherever the series appears.
- The data snapshots are dated 2026-12-20, and nothing refreshes them automatically.
- Regulatory statuses were verified on 2026-12-20 and will go stale. The Part 53 implementing guidance and the rulemakings under the 2025 executive orders were still moving when last checked.
- These schema tables are unused here: `chemicals`, `chemical_families`, `chemical_identifiers`, `products`, `hazard_categories`, `organization_categories`, `reports`, `bookmarks`.

## Next steps, in priority order

1. Locate the specification document and reconcile it with this plan.
2. Run the API suite on PostgreSQL, run CI on GitHub, and run `docker compose up --build`.
3. Get a review of the reactor, fuel cycle, radiation-protection, security and regulatory content by nuclear subject-matter experts and counsel. Resolve the content caveats listed above.
4. Ingest EIA's Uranium Marketing Annual Report (purchases by origin) and NRC/Agreement State licensee counts by state, as aggregates only.
5. Exercise the generative assistant with an API key, including adversarial prompts.
6. Carry out a manual accessibility audit and device testing.
