# Content contract: tables, files, slugs and routes

This file is the single list of every content record key in the Nuclear Reactors, Materials and Waste
Intelligence Atlas. A `related:` entry, a `threats_addressed` list, a `regulations` list or a course
`see_also` route may only point at something listed here. The seed loader reports any dangling key as a
warning and the test suite requires **zero** warnings, so add the slug here first when you add a record.

Knowledge-graph keys are `<prefix>:<slug>`. Sector keys are `sector:<slug>` (see the 16 sectors below).

## Sectors (`sector:`)

chemical, commercial-facilities, communications, critical-manufacturing, dams, defense-industrial-base,
emergency-services, energy, financial-services, food-and-agriculture, government-services-and-facilities,
healthcare-and-public-health, information-technology, nuclear (primary: Sector 14), transportation-systems,
water-and-wastewater

## reactor_designs — `reactors.yaml` — prefix `reactor` — route `/reactors/{slug}`

pwr, bwr, vver, phwr, agr, magnox, rbmk, htgr, sfr, lfr, msr, light-water-smr, microreactor,
research-pool-reactor, fusion-concepts

## fuel_cycle_stages — `fuel_cycle.yaml` — prefix `fuelcycle` — route `/fuel-cycle/{slug}`

mining-and-milling, conversion, enrichment, fuel-fabrication, irradiation, wet-storage, dry-storage,
reprocessing, geologic-disposal, transport

## radionuclides — `radionuclides.yaml` — prefix `isotope` — route `/isotopes/{slug}`

tc-99m, mo-99, i-131, i-123, f-18, ga-68, lu-177, y-90, ra-223, ac-225, rb-82, tl-201, co-60, ir-192,
cs-137, am-241, sr-90, cf-252, h-3, c-14, u-235, u-238, pu-239, pu-238, th-232, rn-222, k-40

## waste_classes — `waste.yaml` — prefix `waste` — route `/waste/{slug}`

spent-nuclear-fuel, high-level-waste, transuranic-waste, gtcc-waste, class-a-llw, class-b-llw, class-c-llw,
mill-tailings, mixed-waste, norm-tenorm, iaea-waste-classes

## applications — `applications.yaml` — prefix `application` — route `/applications/{slug}`

Medicine: pet-imaging, spect-imaging, cardiac-perfusion-imaging, radioiodine-therapy, radioligand-therapy,
targeted-alpha-therapy, radioembolization, brachytherapy, teletherapy, blood-irradiation
Industry: industrial-radiography, nuclear-gauges, medical-device-sterilization, food-irradiation, well-logging,
smoke-detectors, tritium-lighting, sterile-insect-technique
Research: neutron-scattering, neutron-activation-analysis, isotope-production, materials-irradiation-testing,
radiocarbon-dating, environmental-tracers
Energy and space: radioisotope-power-systems, nuclear-process-heat

## segments — `segments.yaml` — prefix `segment` — route `/segments/{slug}`

civilian-nuclear-power, nuclear-medicine (route /medicine), industrial-applications (route /industrial),
scientific-research (route /science), fuel-cycle-industry, radioactive-waste-management, decommissioning,
radioactive-materials-transport, advanced-reactors

## safety_controls — `safety.yaml` — prefix `safety` — route `/safety/{slug}`

defense-in-depth, fundamental-safety-functions, safety-culture, probabilistic-risk-assessment,
deterministic-safety-analysis, passive-safety, redundancy-diversity-independence, single-failure-criterion,
containment-concept, decay-heat-removal, criticality-safety, operating-experience, corrective-action-program,
human-performance, configuration-management, aging-management, severe-accident-management,
reactor-oversight-process

## guidance_topics — `guidance.yaml` — prefix `guidance` — route depends on `module`

module physical-security (route /physical-security/{slug}): graded-approach, deter-detect-delay-respond,
insider-threat-mitigation, radioactive-source-security, transport-security, trustworthiness-reliability,
security-culture, drone-awareness

module emergency-preparedness (route /emergency/{slug}): emergency-planning-zones, protective-actions,
potassium-iodide, public-alerting-communication, emergency-drills-exercises, radiological-emergency-roles,
recovery-and-reentry, medical-radiological-emergencies

module resilience (route /resilience/{slug}): grid-reliability-contribution, diverse-flexible-coping,
workforce-pipeline, fuel-supply-security, isotope-supply-resilience, climate-adaptation, long-term-operation,
supply-chain-quality

module radiation-protection (route /radiation-protection/{slug}): time-distance-shielding, dose-limits,
dosimetry, natural-background-radiation, radon, medical-exposure-justification, contamination-control,
radiation-units

module environment (route /environment/{slug}): lifecycle-emissions, land-use, water-use-thermal-discharge,
effluent-monitoring, groundwater-protection, uranium-mining-legacy, site-restoration, community-engagement

module waste-governance (route /waste-governance/{slug}): consent-based-siting, interim-storage-policy,
deep-geologic-repository-concept, international-repository-programs, nuclear-waste-fund, llw-compacts,
waste-minimization, reprocessing-policy

(The supply-chain strategies in `../relationships.yaml` become guidance records `sc-<slug>` in module
resilience; they are not referenced from content.)

## facility_types — `facility_types.yaml` — prefix `facility` — route `/facilities/{slug}`

light-water-power-plant, research-test-reactor, uranium-mine-mill, in-situ-recovery-facility,
conversion-facility, enrichment-facility, fuel-fabrication-plant, spent-fuel-storage-installation,
llw-disposal-facility, geologic-repository, nuclear-pharmacy, nuclear-medicine-department,
radiation-therapy-center, cyclotron-facility, industrial-irradiator, national-laboratory,
decommissioning-site, isotope-production-facility

## materials — `materials.yaml` — prefix `material` — route `/materials/{slug}`

uranium-ore-concentrate, uranium-hexafluoride, low-enriched-uranium, haleu, thorium, plutonium,
zirconium-alloys, heavy-water, nuclear-graphite, boron-10, control-rod-materials, lithium-7, helium-coolant,
sodium-coolant, molten-salts, enriched-stable-isotopes, reactor-grade-steels, triso-fuel, concrete-shielding

## industry_categories — `ecosystem.yaml` — prefix `category` — route `/ecosystem/{slug}`

power-generation-utilities, uranium-mining-milling, conversion-enrichment, fuel-fabrication-services,
reactor-component-manufacturing, engineering-construction, waste-treatment-disposal,
radioactive-materials-transport, nuclear-medicine-radiopharmacy, industrial-radiation-services,
research-national-labs, regulators-government, decommissioning-services, education-workforce

## technologies — `technologies.yaml` — prefix `technology` — route `/technology/{slug}` (category "Emerging technologies" → `/emerging-tech/{slug}`)

reactor-protection-system, digital-instrumentation-control, plant-process-computer, distributed-control-system,
programmable-logic-controllers, radiation-monitoring-systems, emergency-power-systems, plant-simulators,
data-historians, engineering-workstations, smart-sensors-transmitters, enterprise-it, grid-interface-systems,
physical-security-systems, medical-imaging-systems, linear-accelerators, cyclotrons, gamma-irradiators,
radiography-devices, nuclear-gauge-devices, dosimetry-systems
Emerging technologies: advanced-manufacturing, digital-twins, ai-in-nuclear-operations, accident-tolerant-fuel,
online-monitoring-sensors, fusion-energy-tech, robotics-remote-handling, nuclear-hydrogen-cogeneration

## threat_categories — `threats.yaml` — prefix `threat` — route `/cyber/{slug}`

ransomware, phishing-social-engineering, insider-threat, supply-chain-compromise, counterfeit-parts,
removable-media-malware, advanced-persistent-threat, ot-targeted-malware, ddos, data-theft-ip,
physical-intrusion, uas-drones, radioactive-source-theft-loss, natural-hazards, loss-of-offsite-power,
disinformation

## security_controls — `controls.yaml` — prefix `control` — route `/cyber-defense/{slug}`

Govern: cyber-governance-program, risk-management-strategy, roles-responsibilities,
supply-chain-risk-management, policy-management, workforce-training
Identify: critical-digital-asset-inventory, consequence-based-risk-assessment, vulnerability-management,
threat-intelligence-sharing, configuration-baselines
Protect: defensive-architecture-levels, one-way-data-transfer, network-segmentation, removable-media-controls,
identity-access-management, multifactor-authentication, privileged-access-management, secure-remote-access,
application-allowlisting, patch-management, secure-development-lifecycle, physical-protection-of-digital-assets,
secure-configuration-hardening
Detect: security-monitoring, ot-network-monitoring, anomaly-detection, log-management, integrity-monitoring
Respond: incident-response-plan, cyber-incident-reporting, tabletop-exercises, forensic-readiness
Recover: recovery-planning, offline-backups, lessons-learned

## regulatory_documents — `regulations.yaml` — prefix `regulation` — route `/regulations/{slug}`

Laws: atomic-energy-act, energy-reorganization-act, nwpa, llrwpa, price-anderson-act, umtrca, advance-act-2024,
russian-uranium-import-ban, ira-45u
NRC regulations: 10-cfr-20, 10-cfr-35, 10-cfr-37, 10-cfr-50, 10-cfr-52, 10-cfr-53, 10-cfr-61, 10-cfr-63,
10-cfr-71, 10-cfr-72, 10-cfr-73, 10-cfr-73-54, 10-cfr-110
Other federal: 40-cfr-190, 40-cfr-191, 40-cfr-197, dot-hmr-radioactive, executive-orders-2025-nuclear
Guidance and standards: nrc-rg-5-71, nei-08-09, nist-csf-2, nist-sp-800-82r3, isa-iec-62443, iec-62645
International: iaea-sf-1, iaea-gsr-part-3, iaea-nss-17-t, iaea-nss-13, cppnm-a, joint-convention,
convention-nuclear-safety

## incidents — `incidents.yaml` — prefix `incident` — route `/incidents/{slug}`

windscale-1957, sl-1-1961, browns-ferry-fire-1975, three-mile-island-1979, chernobyl-1986, goiania-1987,
tokaimura-1999, davis-besse-head-2002, davis-besse-slammer-2003, browns-ferry-2006-network, hatch-2008-update,
mo-99-shortage-2009, stuxnet-2010, fukushima-daiichi-2011, wipp-2014, khnp-2014

## organizations — `organizations.yaml` — prefix `org` — route `/organizations/{slug}`

Government: nrc, doe, doe-ne, doe-em, nnsa, epa, cisa, fema, phmsa, fda, nist, nwtrb, organization-of-agreement-states, crcpd
National laboratories: idaho-national-laboratory, oak-ridge-national-laboratory, argonne-national-laboratory,
pacific-northwest-national-laboratory, sandia-national-laboratories, los-alamos-national-laboratory,
lawrence-livermore-national-laboratory, savannah-river-national-laboratory
International: iaea, oecd-nea, wano, world-nuclear-association, wins
Industry and professional bodies: inpo, nei, epri, ans, snmmi, aapm, astro, asme, ieee, iec, isa
Companies: constellation-energy, duke-energy, southern-company, tva, dominion-energy, nextera-energy, vistra,
entergy, westinghouse, ge-vernova, framatome, bwxt, centrus-energy, cameco, urenco, orano, holtec, nuscale,
terrapower, x-energy, kairos-power, oklo, curium, lantheus, northstar-medical, novartis

## learning_courses — `courses.yaml` — prefix `course` — route `/academy/{slug}`

introduction-to-critical-infrastructure, introduction-to-the-nuclear-sector, how-reactors-work,
nuclear-electricity-and-the-grid, the-nuclear-fuel-cycle, radiation-basics, nuclear-medicine-fundamentals,
industrial-and-research-uses, radioactive-waste-management, nuclear-safety-principles,
radiation-protection-alara, nuclear-regulatory-framework, nuclear-cybersecurity-fundamentals,
defensive-architecture, physical-protection-principles, radiological-emergency-preparedness,
lessons-from-nuclear-incidents, advanced-reactors-and-the-future, environmental-stewardship,
energy-data-literacy

## assessment_templates — `assessment_templates.yaml` — prefix `assessment`

nuclear-cyber-governance-maturity-v1

## simulation_models — `../../synthetic/simulation_models.content.yaml` — prefix `simulation`

fleet-availability, isotope-supply-disruption, licensing-review-pipeline, spent-fuel-storage-capacity,
emergency-notification-drill

## Application routes (for course `see_also`)

/overview /ecosystem /atlas /graph /cross-sector /generation /international /reactors /fuel-cycle /materials
/facilities /organizations /industries /economy /medicine /industrial /science /isotopes /waste
/waste-governance /environment /segments/decommissioning /supply-chain /technology /cyber /cyber-defense
/physical-security /safety /radiation-protection /incidents /regulations /emergency /resilience /simulation
/research /emerging-tech /academy /reports /data /assistant /assessment
plus any detail route listed above, e.g. /reactors/pwr, /isotopes/tc-99m, /regulations/10-cfr-73-54.

## Core source slugs (defined in `../sources.yaml`)

applied-insight-editorial, applied-insight-synthetic, cisa-sectors, cisa-nuclear-sector, cisa-cpg, cisa-ics,
cisa-stopransomware, nrc, nrc-reading-room, nrc-reactors, nrc-materials, nrc-waste, nrc-security, nrc-cyber,
nrc-backgrounders, nrc-glossary, nrc-event-reports, ecfr, federal-register, congress-gov, doe-ne, doe-em,
doe-osti, nnsa, epa-radiation, epa-radtown, fema-rep, fda-radiation, iaea, iaea-safety-standards,
iaea-nuclear-security-series, iaea-pris, iaea-livechart, iaea-ines, oecd-nea, nndc, nist-csf-2,
nist-sp-800-82r3, nist-sp-800-61, mitre-attack-ics, isa-62443, eia, ember, bls-qcew, openalex, census-naics,
world-nuclear-association, ipcc-ar6-wg3, unscear, ncrp, icrp, snmmi, nwtrb, gao, crs, us-atlas
