# Seed content format

Each file in this directory is YAML with this shape:

```yaml
table: <table name>            # see list below
sources:                       # OPTIONAL extra sources not already in ../sources.yaml
  - {slug: some-slug, name: "...", publisher: "...", url: "https://...", license: "...", access_method: manual}
items:
  - slug: kebab-case-unique-within-table
    name: Display name
    category: Grouping label used for filters
    summary: One or two plain-language sentences a beginner can follow.
    details:                   # ordered mapping; values are a string or a list of strings
      some_field: text
      other_field: [item, item]
    sources: [source-slug, ...]          # at least one; slugs from ../sources.yaml or this file's `sources`
    related: ["control:network-segmentation", "GUIDED_BY regulation:nist-csf-2"]
    last_verified: 2026-12-14
    # plus table-specific top-level fields listed below
```

`related` entries are knowledge-graph keys `<prefix>:<slug>`, optionally preceded by a relationship
type (default `RELATED_TO`). Allowed types: BELONGS_TO, CLASSIFIED_AS, USED_IN, PRODUCES_CATEGORY,
DEPENDS_ON_CATEGORY, SUPPLIES_CATEGORY, RELATED_TO, REGULATED_BY, GUIDED_BY, PROTECTED_BY,
MITIGATED_BY, ASSOCIATED_WITH, REPORTED_BY, STUDIED_IN, DOCUMENTED_IN, LOCATED_IN_REGION.

Key prefixes: `technology:` `threat:` `control:` `safety:` `guidance:` `facility:` `regulation:`
`incident:` `reactor:` `fuelcycle:` `isotope:` `waste:` `application:` `industry:<naics code>`
`category:` (ecosystem category) `org:` `sector:` `material:` `course:` `segment:` `source:`.
**Every key must appear in [SLUGS.md](SLUGS.md).**
A key that points at a slug that does not exist is reported by the loader and dropped.

## Tables and their fields

| table | file | prefix | top-level extras | `details` keys (in order) |
|---|---|---|---|---|
| technologies | technologies.yaml | technology | — | layer (enterprise_it / ot / safety / medical / cross), what_it_does, why_it_matters, role_in_sector, related_systems[], safety_considerations, defensive_practices[], standards_and_resources[] |
| threat_categories | threats.yaml | threat | — | business_consequences[], defensive_principles[], prevention[], detection[], incident_response[], recovery[], workforce_education[], guidance[] |
| security_controls | controls.yaml | control | — | csf_function (Govern / Identify / Protect / Detect / Respond / Recover), objective, threats_addressed[] (threat slugs), description, implementation_considerations[], roles[], evidence[], verification[], standards[], limitations, ot_safety_note |
| safety_controls | safety.yaml | safety | — | what_it_is, why_it_matters, key_elements[], common_pitfalls[], related_requirements[] |
| guidance_topics | guidance.yaml | guidance | module (physical-security / emergency-preparedness / resilience / radiation-protection / environment / waste-governance) | principles[], checklist[], training_points[] |
| facility_types | facility_types.yaml | facility | — | purpose, role_in_sector, activities[], resource_requirements[], workforce_roles[], environmental_considerations, safety_practices[], security_and_cyber_considerations[], regulations[] (regulation slugs), public_information[] |
| regulatory_documents | regulations.yaml | regulation | issuing_authority, jurisdiction, doc_type (law / regulation / proposed_rule / voluntary_standard / guidance / program / treaty / executive_order), publication_date, revision_date, effective_date, legal_status, official_url, versions[] ({label, date, change_summary}) | scope, applicability, relevant_controls[] |
| incidents | incidents.yaml | incident | date, incident_category (reactor_accident / radiological_source / criticality / cyber / supply / waste_facility / equipment_degradation), investigation_status, official_url, lessons[] ({lesson, kind: safety_lesson / defensive_recommendation, evidence_status: verified / preliminary / unverified}) | ines_level, documented_facts[], consequences, findings[], unknowns[], remediation |
| reactor_designs | reactors.yaml | reactor | generation, coolant, moderator, fuel, deployment_status (operating / historical / demonstration / in_development / concept) | how_it_works, key_features[], safety_characteristics[], fuel_cycle_notes, deployment (country-level, no plant names), advantages[], challenges[] |
| fuel_cycle_stages | fuel_cycle.yaml | fuelcycle | stage_order (int), phase (front_end / service / back_end) | what_happens, inputs[], outputs[], key_materials[], safety_and_environment, safeguards_and_security_notes (high level only), market_and_policy |
| radionuclides | radionuclides.yaml | isotope | symbol (e.g. "Tc-99m"), element, mass_number, half_life (text as published), half_life_seconds (float), decay_modes[], origin (natural / reactor / accelerator / fission_product / decay_product) | primary_emissions, production_overview (one sentence, no procedures), uses[], radiation_protection, regulatory_context, educational_note |
| waste_classes | waste.yaml | waste | jurisdiction (US / IAEA), classification_basis | what_it_is, origin[], characteristics, management_pathway[], disposal_options[], regulatory_framework[], current_status |
| applications | applications.yaml | application | domain (medicine / industry / research / energy_space) | what_it_is, how_it_works (conceptual), radionuclides_or_sources[], benefits[], radiation_safety, regulation[], scale_and_access |
| materials | materials.yaml | material | — | what_it_is, role_in_nuclear_sector, typical_sources[], derived_product_categories[], resilience_considerations |
| segments | segments.yaml | segment | naics[] (codes) | what_it_is, why_it_matters, major_activities[], value_chain[], key_uses[], trends[], sustainability, sections[] (optional extra `Heading :: paragraph` strings) |
| organizations | organizations.yaml | org | website, hq_country, org_type, parent (org slug) | role_in_sector, activities[], research_areas[], safety_commitments, educational_resources[] |
| industry_categories | ecosystem.yaml | category | crosswalk[] ({system, code, title, note}) | role, examples[], relationship_to_sector |
| learning_courses | courses.yaml | course | level (beginner / intermediate / advanced), modules[] ({slug, title, body[] paragraphs, key_terms[] ({term, definition}), see_also[] (app routes)}), quiz[] ({q, options[], answer (0-based index), explain}) | objectives[], further_reading[] (source slugs) |

Dates are ISO `YYYY-MM-DD` (or `YYYY` when only the year is certain); use `null` when unknown.
Never invent statistics, citations, CAS numbers or URLs. Omit what you cannot support.

## Public disclosure and educational boundaries (apply to every file)

Write for students, engineers, defenders, researchers and policymakers. Describe how things work and how
they are kept safe and secure, never how to defeat them. Do **not** include: locations, layouts or
security arrangements of real facilities; quantities or whereabouts of nuclear or radioactive material;
safeguards information or design-basis-threat details; weapons-relevant design, enrichment or
reprocessing process parameters; exploit, intrusion or bypass techniques; any ranking or labelling of
real sites' weaknesses. Historical incidents are summarised from official investigations as lessons.
Name plants only where an official investigation of a historical incident does so.
