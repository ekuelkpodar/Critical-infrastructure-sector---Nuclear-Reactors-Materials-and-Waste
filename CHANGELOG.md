# Changelog

## 0.2.0 — 2026-12-20 (unreleased): Nuclear Reactors, Materials, and Waste Intelligence Atlas

Sector 14, built on the Chemical Intelligence Atlas codebase and design system.

### Added
- Sector configuration for Nuclear (CISA Sector 14). The default `ATLAS_SECTOR` is `nuclear`, and each sector carries its CISA source and NAICS roots.
- Migration `0002` adds the reactor design, fuel cycle stage, radionuclide, waste class and application tables.
- Ingestion adapters, with dated snapshots and parser tests:
  - EIA: generation, nuclear share, capacity, and fleet-wide outages.
  - Ember: national nuclear generation, share and capacity.
  - BLS QCEW: NAICS 221113, private and federal kept separate.
  - OpenAlex: nuclear research.
- Seed content:
  - Reactors, fuel cycle and materials: 15 reactor designs, 10 fuel cycle stages, 19 materials.
  - Isotopes and applications: 27 radionuclides, 26 applications.
  - Stewardship, safety and security: 11 waste classes, 18 safety topics, 53 guidance topics, 29 technologies, 16 threat categories, 36 controls.
  - Incidents, regulation and organisations: 16 incident case studies, 40 regulatory records, 64 organisations.
  - Learning: 20 courses.
  - Relationships: cross-sector flows with all 15 sectors, and a category-level supply chain.
- New pages: electricity generation, international comparison, reactors, fuel cycle, materials, nuclear medicine, industrial applications, scientific research, radionuclide explorer with decay curves, waste, waste governance, radiation protection, environment.
- Five administrative simulation models on fictional systems.
- Nuclear-specific assistant screening: weapons, material acquisition, offensive, targeting and prompt-injection requests.
- Optional `ATLAS_E2E_CHROMIUM` setting, to run the e2e suite and the screenshot script with an installed Chromium.

### Changed
- Branding: "Nuclear Intelligence Atlas", Applied Insight, Sector 14 of 16. The navigation now has 8 groups and 39 modules.
- Cross-sector directions are now `to_primary` / `from_primary`; legacy `to_chemical` is still read.
- `formatValue(x, "percent")` no longer adds a "+" sign unless `{ signed: true }` is passed.

### Removed
- Chemical-only adapters (CBP, BLS series, FAOSTAT, TRI, PubChem fetch, Census trade) and pages (chemicals, fertilizer, raw materials, process safety, statistics, trade). The schema tables remain for the unified platform.

## 0.1.0 — 2026-12-15 (unreleased)

First working version.

### Added
- FastAPI backend with a 49-table schema, Alembic migration, SQLite and PostgreSQL support, and the `atlas` CLI (migrate, seed, ingest, review, set-role, serve).
- Publication workflow, data classifications, role-based access and a server-side disclosure layer.
- Ingestion adapters for Census County Business Patterns, BLS, FAOSTAT, EPA TRI, PubChem, OpenAlex and Census international trade (the last not yet run), with validation, versioned snapshots and a review queue.
- Seed content: 55 industries, 54 chemicals, 49 security controls, 29 technologies, 13 threat categories, 15 process-safety topics, 38 guidance topics, 12 incident case studies, 20 regulatory documents, 69 organisations, 24 courses; knowledge graph of 546 nodes and 2,625 edges.
- Next.js application with 36 modules: dashboard, taxonomy, encyclopedia with 3D structures, state atlas, knowledge graph, supply chain, cross-sector explorer, statistics explorers, security and safety libraries, simulation laboratory, research index, academy, reports and sharing, assistant, private self-assessment, data registry, administration.
- Accounts with sessions, CSRF protection, rate limiting, audit log and account deletion.
- Test suites: 68 API tests, 12 unit tests, 84 end-to-end, accessibility and mobile tests.
- Documentation set, CI workflow (passing on GitHub Actions) and a Docker Compose stack (not yet run).
- README screenshots (`scripts/capture-screenshots.mjs`) and a static project page for GitHub Pages (`docs/index.html`).

### Fixed during verification
- Region code columns were too narrow for census-region codes on PostgreSQL.
- Charts could take their first paint with light-theme colours in dark mode.
- The assistant's request screen missed some instruction-override phrasings.
- Small touch targets in related-link lists; horizontal overflow on the overview page at phone width.
- Uvicorn's access log recorded query strings; it is now disabled in favour of the path-only structured log.
- Deleting an account now also deletes that user's published collections.
- A fresh clone could not build the web app because `apps/web/public/` did not exist (found by the first CI run).
- Radar chart axis labels were clipped in narrow cards; long names now wrap.
