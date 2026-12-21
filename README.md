# Nuclear Reactors, Materials, and Waste Intelligence Atlas

**Understanding civilian nuclear energy, radioactive materials and waste stewardship** · Applied Insight · Sector 14 of the 16 U.S. critical infrastructure sectors

A working web application for learning about the U.S. Nuclear Reactors, Materials, and Waste Sector: how much electricity nuclear power provides nationally and by state, how the U.S. compares internationally, how reactors and the fuel cycle work, how radioactive materials are used in medicine, industry and research, how waste is governed, and how the sector stays safe, secure and resilient. It is built for students, engineers, clinicians, defenders, researchers and policymakers.

It is deliberately **not** a plant directory or a reconnaissance tool. It holds no plant locations, unit-level operating data, material quantities or locations, safeguards or security information, network details, or security assessments of real organisations. See [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md).

It follows the architecture, design system and rules of the Chemical Intelligence Atlas (Sector 1) and shares its codebase, so the two can later be merged into the unified 16-sector platform.

![National overview: KPI cards with period, scope, source and verification date](docs/screenshots/overview.png)

## Screenshots

All screenshots show the running application with the data committed in this repository. Regenerate them with `node scripts/capture-screenshots.mjs` while the app is running.

| | |
|---|---|
| **Geographic atlas**: nuclear share of generation by state, with a ranking and an accessible table. No plant locations.<br>![Geographic atlas](docs/screenshots/atlas.png) | **Electricity generation**: the national mix, the nuclear trend and a state picker, all from EIA.<br>![Electricity generation](docs/screenshots/generation.png) |
| **International comparison**: nuclear share by country and the World, EU and OECD trend, from Ember.<br>![International comparison](docs/screenshots/international.png) | **Radionuclide explorer**: half-life, decay curve, uses and sources for 27 radionuclides.<br>![Technetium-99m profile](docs/screenshots/isotope.png) |
| **Knowledge graph**: guided paths from ore to electricity, reactor to patient, and spent fuel stewardship.<br>![Knowledge graph](docs/screenshots/graph.png) | **Reactor technologies**: 15 designs from light-water reactors to microreactors, at a conceptual level.<br>![Reactor technologies](docs/screenshots/reactors.png) |
| **Waste stewardship**: waste classes, the governance behind them and the policy debate.<br>![Waste classes](docs/screenshots/waste.png) | **Supply chain**: category-level value chain, each link labelled with its evidence status.<br>![Supply chain](docs/screenshots/supply-chain.png) |
| **Cyber defense library**: 36 defensive controls organised by NIST CSF 2.0 function.<br>![Cyber defense control library](docs/screenshots/cyber-defense.png) | **Administrative simulation laboratory**: five seeded models on fictional systems, with sensitivity analysis over defensive levers.<br>![Simulation laboratory](docs/screenshots/simulation.png) |
| **Cyber governance self-assessment**: private, 13 domains, radar profile and roadmap.<br>![Self-assessment](docs/screenshots/assessment.png) | **Regulatory intelligence**: 40 laws, rules, orders, treaties and standards, each with a legal status and verification date.<br>![Regulatory library](docs/screenshots/regulations.png) |

Light and dark themes are both supported ([overview in the light theme](docs/screenshots/overview-light.png)). The [learning academy](docs/screenshots/academy.png) has 20 courses.

## What is in it

39 modules in eight groups, plus the assistant and the self-assessment:

| Group | Modules |
|---|---|
| Explore | National overview (KPIs with full provenance), sector ecosystem, state-level geographic atlas, knowledge graph, cross-sector dependencies with all 15 other sectors |
| Nuclear energy | Electricity generation (EIA, national and by state), international comparison (Ember), 15 reactor designs, 10 fuel cycle stages, 19 nuclear materials, 18 generic facility types, 64 organisations, NAICS classification, workforce and economy (BLS QCEW) |
| Applications | Nuclear medicine, industrial applications, scientific research (26 applications), radionuclide explorer (27 radionuclides with decay curves) |
| Stewardship | 11 waste classes, waste governance, environmental stewardship, decommissioning, supply chain |
| Safety and security | Industrial technology (IT/OT), 16 cyber threat categories, 36 defensive controls by NIST CSF 2.0 function, physical security, 18 nuclear safety topics, radiation protection, 16 incident case studies from official investigations, 40 regulatory records, emergency preparedness, resilience |
| Research and simulation | Administrative simulation laboratory (5 models), research index (OpenAlex), emerging technologies |
| Learn | Learning academy (20 courses, 60 lessons, 100 quiz questions), reports and shareable collections |
| Data and methodology | Source registry, datasets, pipeline, review queue, roles, audit log |

**Real data loaded today** (8,549 observations, each with its period, source and dataset version):

| Dataset | Source | Rows |
|---|---|---|
| Net generation by state and energy source, annual 2001–2025; monthly national nuclear generation | EIA Open Data API v2 | 3,147 |
| Nuclear net summer capacity by state | EIA State Electricity Profiles | 775 |
| Fleet capacity and capacity in outage, monthly means of daily fleet-wide values | EIA | 720 |
| Nuclear generation, share and capacity for countries plus World, EU and OECD | Ember Yearly Electricity Data | 3,039 |
| NAICS 221113 employment, wages and establishments by state, private and federal kept separate | BLS QCEW | 868 (507 withheld by BLS) |
| Research publications | OpenAlex | 150 works |

What is **not** loaded is listed in [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) and shown in the app as "not available" rather than estimated.

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) (it installs Python 3.11 for you), Node 22 and pnpm.

```bash
pnpm setup        # uv sync, pnpm install, create the database, load seeds and data snapshots
pnpm dev:api      # terminal 1 - API on http://127.0.0.1:8000  (docs at /api/docs)
pnpm dev:web      # terminal 2 - web app on http://localhost:3000
```

No configuration is needed: the default database is a SQLite file at `data/atlas.db`, and all data comes from snapshots committed under `data/seeds/`. To use PostgreSQL, an AI model for the assistant, or your own EIA API key, copy `.env.example` to `.env`.

```bash
uv run atlas ingest eia        # refresh a dataset (eia | ember | qcew | openalex); EIA works with its public DEMO_KEY
uv run atlas review list       # fresh ingests wait here until an administrator approves them
ATLAS_DATABASE_URL=postgresql://localhost/atlas uv run atlas migrate && uv run atlas seed
docker compose up --build      # PostgreSQL + API + web (see infrastructure/README.md for its status)
```

To get an administrator account, set `ATLAS_BOOTSTRAP_ADMIN_EMAIL` before registering with that address, or run `uv run atlas set-role <email> administrator`.

## Tests

```bash
pnpm test:api     # 97 pytest tests: rules, parsers, API, disclosure, assistant screening, auth, privacy isolation
pnpm test:web     # 12 Vitest unit tests
pnpm test:e2e     # 114 Playwright tests: every route and representative detail pages, key flows, axe accessibility (light and dark), mobile
pnpm typecheck && uv run ruff check .
uv run python scripts/check_content.py   # content contract: every cross-reference resolves
```

To run the e2e suite with an already-installed Chromium instead of a Playwright download, set `ATLAS_E2E_CHROMIUM=/path/to/chrome`.

## Repository layout

```
apps/api            FastAPI application, CLI (`atlas`), seed loader
apps/web            Next.js application (App Router)
packages/sector-core   settings, database models, publication workflow, disclosure rules, sector registry
packages/ui, types, visualizations   shared React primitives, TypeScript contracts, chart/map/graph components
services/ingestion  source adapters (eia, ember, qcew, openalex) and validation
services/analytics  observation queries, assessment scoring        services/knowledge-graph  graph builder
services/simulation simulation models                              services/research   search index and assistant
data/seeds          registry, taxonomy, relationships, content (YAML) and dated data snapshots
data/synthetic      fictional simulation definitions
database/migrations Alembic migrations                             tests/api, tests/e2e  automated tests
docs                design system, screenshots and the GitHub Pages project page (docs/index.html)
```

## Documentation

[ARCHITECTURE.md](ARCHITECTURE.md) · [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (status of everything, including what is unfinished) · [METHODOLOGY.md](METHODOLOGY.md) · [DATA_SOURCES.md](DATA_SOURCES.md) · [DATA_DICTIONARY.md](DATA_DICTIONARY.md) · [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) · [SECURITY.md](SECURITY.md) · [PRIVACY.md](PRIVACY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md)

## Important notices

For educational and research use only. This is not legal, medical, radiation-protection, safety, security or compliance advice. Statistics are dated observations from the cited sources, with their limitations stated beside them; check the source before relying on a figure. The cyber governance self-assessment was designed for this platform and is for education only. It is not an NRC inspection, not a 10 CFR 73.54 compliance determination, and not a NIST certification. Simulations run on fictional systems and make no prediction about any real plant, supplier or regulator.
