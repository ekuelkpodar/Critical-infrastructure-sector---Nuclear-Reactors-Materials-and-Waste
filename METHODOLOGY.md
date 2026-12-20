# Methodology

## Principles

1. **Observed, dated, sourced.** Every statistic is an observation published by a named source for a stated period. The Atlas stores it with that period and never relabels it as "current".
2. **No invention.** The platform does not estimate, interpolate, forecast or back-fill missing values. An indicator without verified data is shown as *not available*, with the reason.
3. **Missing is not zero.** A withheld or absent value is stored as NULL with a suppression status and is rendered as a dash, excluded from totals and rankings, and drawn in a separate "no data" colour on maps.
4. **Like with like.** Figures from different programs are never combined into one series, even when they share a name.

## Indicators and their caveats

- **Net generation (EIA).** Electricity produced minus what plants use themselves, all sectors (EIA sector 99), in GWh (EIA's thousand MWh, converted 1:1). Annual by state from 2001; monthly national nuclear generation from 2015. The latest year and recent months are preliminary and revised by EIA; each refresh is a new dataset version. The national mix lists selected energy sources only, so the parts do not sum exactly to the total. Small-scale rooftop solar is not in "all sources".
- **Nuclear share of generation (computed).** Nuclear net generation divided by net generation from all sources, same state and year, both from EIA. It is labelled as computed by the Atlas. A state's share of *generation* is not the share of the electricity its residents *consume*: states trade electricity across the grid.
- **Net summer capacity (EIA State Electricity Profiles).** Maximum output under summer peak conditions, nuclear generators, all producer types. Lower than nameplate capacity. States with no nuclear generators report no row, which the Atlas shows as not available rather than zero.
- **Fleet capacity and outages (EIA).** EIA publishes daily fleet-wide values; the Atlas averages them to calendar months and withholds months with fewer than 20 daily values. Outages include planned refuelling and maintenance, which are normal operation, as well as unplanned events; the data does not distinguish them. The Atlas deliberately does not load EIA's unit-level outage data.
- **International comparison (Ember).** National nuclear generation, share and capacity as published in Ember's Yearly Electricity Data (CC BY 4.0), plus World, EU and OECD aggregates. Ember harmonises national statistics, so U.S. values differ slightly from EIA's; the U.S. analysis uses EIA. Capacity definitions vary by country.
- **Workforce (BLS QCEW).** NAICS 221113 Nuclear Electric Power Generation, annual averages, nation and states. Private ownership and federal ownership (the Tennessee Valley Authority is a federal corporation) are separate series and are never added together. BLS withholds many state cells for confidentiality; they are stored as NULL with `suppressed_by_source`. A QCEW establishment is a reporting unit, not a power plant. The code excludes fuel cycle, medical, industrial, research, engineering and waste activity, and contractors who support plants during outages are counted in their own employer's industry.
- **Change indicators** (for example the change in a state's nuclear generation between two years) are computed only between two observations of the same metric from the same dataset, and shown on a diverging scale.
- **Radioactive decay curves.** Computed from the half-life in each radionuclide record with the exponential decay law; they are physics, not data, and do not model daughter products.

**Not loaded, and shown as not available:** plant- or unit-level data of any kind; radioactive materials licence counts; Agreement State programme indicators; isotope production or supply volumes; waste and spent fuel inventories; nuclear medicine procedure counts; decommissioning fund balances. Where public aggregate sources for these exist, they are listed in `IMPLEMENTATION_PLAN.md` as pending.

## Content

Explanatory content (reactor designs, fuel cycle stages, radionuclides, waste classes, applications, technologies, controls, regulations, incidents, courses) is original summary text written for the Atlas, each record citing registry sources. Fuel cycle and reactor content stays conceptual: no enrichment, reprocessing or weapons-relevant parameters. Radionuclide half-lives and decay modes come from evaluated nuclear data (NNDC, IAEA LiveChart). Incident case studies report findings from official investigations and separate documented facts from unknowns; where a fact could not be confirmed (for example an INES rating that was never assigned), the record says so. Regulatory entries record a legal status and the date it was last verified.

## Knowledge graph

Nodes are published records and categories; edges are derived from the cross-references in the seed content. Each edge stores its source, an evidence statement, a confidence level, a verification status and a review date. Supply-chain and cross-sector edges link **categories of industry**, labelled *documented*, *widely accepted* or *illustrative*; widths in diagrams are uniform because no flow quantities are loaded.

## Simulations

All five models are synthetic teaching models on fictional systems with abstract units. Results depend on the stated assumptions, are reproducible from the seed, and are labelled synthetic in the UI and in exports. Monte Carlo outputs show the median with a 5th–95th percentile band. Sensitivity analysis varies defensive levers one at a time; the models do not search for damaging scenarios and cannot be pointed at real facilities.

## Maturity self-assessment

Thirteen domains, four practices each, rated 0–5 (0 = not assessed). A domain score is the mean of its **rated** practices; unrated practices are excluded rather than counted as zero. The overall score is the mean of rated domains. The roadmap lists practices at level 1 ("Now"), level 2 ("Next") and level 3 without confirmed evidence ("Later"). The baseline shown on the radar chart (level 3) is illustrative. This is an educational instrument designed for this platform; it is not a NIST assessment, a certification, or evidence of regulatory compliance.

## Assistant

Requests are screened for unsafe or out-of-scope intent, then answered from the top-ranked passages of published Atlas content. Without an API key the answer is the passages themselves; with one, a model writes a short answer restricted to those passages and must cite them. Citations are registry sources attached to the retrieved records, so they cannot be invented. Retrieved text is treated as data, not instructions.

## Research index

Publications are retrieved from OpenAlex by fixed topic queries and ranked by citation count. This is a bibliographic convenience, not a systematic review: some highly cited results are only loosely related to the nuclear sector, and inclusion is not endorsement.
