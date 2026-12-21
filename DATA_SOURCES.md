# Data sources

_Generated from the source registry by `scripts/generate_data_docs.py`; edit `data/seeds/sources.yaml`, not this file._

Every statistic and every content record in the Atlas cites one or more of the sources below. A source being listed does **not** mean all of its data is loaded: the **Datasets** table shows exactly what is in the database, and the status column is the truth about coverage.

## Datasets

| Dataset | Source | Status | Version (retrieved) | Rows | Update frequency | Coverage | Limitations |
|---|---|---|---|---|---|---|---|
| **BLS QCEW - nuclear electric power generation (NAICS 221113) by state** (`bls-qcew-nuclear`) | Quarterly Census of Employment and Wages | Loaded | 2026-12-20 | 868 | Quarterly at source; annual averages published about six months after year end | United States and states; annual averages for the years retrieved | NAICS 221113 counts establishments classified as nuclear electric power generation. It does not include fuel-cycle, medical, industrial, research or waste activities, and some employees supporting nuclear plants may be classified under other utility codes. Many state cells are withheld for confidentiality. |
| **EIA U.S. nuclear fleet capacity and outages (monthly means)** (`eia-nuclear-outages`) | U.S. Energy Information Administration Open Data (API v2) | Loaded | 2026-12-20 | 720 | Daily at source; refreshed in the Atlas on ingestion | United States, monthly from January 2007 | A monthly mean hides day-to-day variation. Capacity out of service includes planned refuelling outages, which are a normal part of operation, as well as unplanned outages; the data does not distinguish them. |
| **EIA net generation by state and energy source** (`eia-generation`) | U.S. Energy Information Administration Open Data (API v2) | Loaded | 2026-12-20 | 3,147 | Monthly (EIA Electric Power Monthly); annual values final about ten months after year end | United States and 50 states plus DC; annual from 2001; monthly national nuclear generation from January 2015 | Net generation excludes the electricity plants use themselves. The national mix shows selected energy sources only, so the parts do not sum exactly to the total (other gases, pumped storage, biomass and others are omitted). Small-scale (rooftop) solar is not included in 'all sources'. The most recent year can be preliminary and revised by EIA. |
| **EIA nuclear net summer capacity by state** (`eia-nuclear-capacity`) | U.S. Energy Information Administration Open Data (API v2) | Loaded | 2026-12-20 | 775 | Annual | United States and states with nuclear capacity; annual from 2001 | Net summer capacity is the maximum output in summer peak conditions and is lower than nameplate capacity. A state with no nuclear generators reports no row rather than zero. |
| **Ember national nuclear generation, share and capacity** (`ember-global-nuclear`) | Ember Yearly Electricity Data | Loaded | 2026-12-20 | 3,039 | Annual (Ember Yearly Electricity Data) | Countries listed in the Atlas region registry plus World, EU and OECD; 2000 to the latest Ember release | Ember harmonises national statistics from many sources; values for the United States can differ slightly from EIA's series. Capacity definitions vary by country. National totals only. |
| **OpenAlex research works on nuclear energy, materials and waste** (`openalex-nuclear-sector-works`) | OpenAlex | Loaded | 2026-12-20 | 150 | On ingestion | Global literature, 2005 onward | Automated keyword retrieval; some works are only loosely related. Citation counts change continuously. Inclusion is not an endorsement. |

## How to refresh a dataset

```bash
uv run atlas ingest <cbp|bls|faostat|tri|pubchem|openalex|trade>   # download, validate, store as a new version (status: validated)
uv run atlas review list                                           # see the review queue
uv run atlas review approve <id>                                   # publish (administrator action; also available at /admin)
```

`trade` needs a free Census API key in `ATLAS_CENSUS_API_KEY`. Snapshots are written to `data/seeds/snapshots/<dataset>/<date>.json` so a clone can be seeded without network access. Raw downloads go to `data/raw/` (git-ignored). Facility-level source files (EPA TRI) are aggregated in memory to state and national totals; facility rows are never stored.

## Source registry

| Source | Publisher | Licence or terms | Access | Used for |
|---|---|---|---|---|
| Applied Insight editorial content | Applied Insight | Educational content written for this platform | manual | Explanatory text written for the Atlas. Not a statistical source. |
| Applied Insight synthetic data | Applied Insight | Fictional data | generated | Fictional networks and parameters used only by the Simulation Laboratory. |
| [National Nuclear Data Center](https://www.nndc.bnl.gov/) | Brookhaven National Laboratory | U.S. Government work (public domain) | manual | — |
| [Congressional Research Service reports](https://crsreports.congress.gov/) | Congressional Research Service | U.S. Government work (public domain) | manual | — |
| [Critical Infrastructure Sectors](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Cross-Sector Cybersecurity Performance Goals](https://www.cisa.gov/cross-sector-cybersecurity-performance-goals) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Industrial Control Systems resources](https://www.cisa.gov/topics/industrial-control-systems) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Nuclear Reactors, Materials, and Waste Sector](https://www.cisa.gov/topics/critical-infrastructure-security-and-resilience/critical-infrastructure-sectors/nuclear-reactors-materials-and-waste-sector) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [StopRansomware Guide](https://www.cisa.gov/stopransomware) | Cybersecurity and Infrastructure Security Agency | U.S. Government work (public domain) | manual | — |
| [Ember Yearly Electricity Data](https://ember-energy.org/data/yearly-electricity-data/) | Ember | CC BY 4.0 | bulk_download | Global yearly generation file downloaded from files.ember-energy.org. |
| [Radiological Emergency Preparedness Program](https://www.fema.gov/emergency-managers/practitioners/hazardous-response-capabilities/radiological) | Federal Emergency Management Agency | U.S. Government work (public domain) | manual | — |
| [Executive Order 14299, Deploying Advanced Nuclear Reactor Technologies for National Security](https://www.federalregister.gov/documents/2025/05/29/2025-09796/deploying-advanced-nuclear-reactor-technologies-for-national-security) | Federal Register / Executive Office of the President | U.S. Government work (public domain) | manual | — |
| [Executive Order 14300, Ordering the Reform of the Nuclear Regulatory Commission](https://www.federalregister.gov/documents/2025/05/29/2025-09798/ordering-the-reform-of-the-nuclear-regulatory-commission) | Federal Register / Executive Office of the President | U.S. Government work (public domain) | manual | — |
| [Executive Order 14301, Reforming Nuclear Reactor Testing at the Department of Energy](https://www.federalregister.gov/documents/2025/05/29/2025-09799/reforming-nuclear-reactor-testing-at-the-department-of-energy) | Federal Register / Executive Office of the President | U.S. Government work (public domain) | manual | — |
| [Executive Order 14302, Reinvigorating the Nuclear Industrial Base](https://www.federalregister.gov/documents/2025/05/29/2025-09801/reinvigorating-the-nuclear-industrial-base) | Federal Register / Executive Office of the President | U.S. Government work (public domain) | manual | — |
| [Cyber Security Event Notifications (final rule, 2 Nov 2015)](https://www.federalregister.gov/documents/2015/11/02/2015-27855/cyber-security-event-notifications) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Licenses, Certifications, and Approvals for Nuclear Power Plants (final rule, 28 Aug 2007)](https://www.federalregister.gov/documents/2007/08/28/07-3861/licenses-certifications-and-approvals-for-nuclear-power-plants) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Medical Use of Byproduct Material - Medical Event Definitions, Training and Experience (final rule, 16 Jul 2018)](https://www.federalregister.gov/documents/2018/07/16/2018-14852/medical-use-of-byproduct-material-medical-event-definitions-training-and-experience-and-clarifying) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Mitigation of Beyond-Design-Basis Events (final rule, 9 Aug 2019)](https://www.federalregister.gov/documents/2019/08/09/2019-16600/mitigation-of-beyond-design-basis-events) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Modernizing Materials Licensing (proposed rule, 24 Jun 2026)](https://www.federalregister.gov/documents/2026/06/24/2026-12702/modernizing-materials-licensing) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Modernizing Security Requirements (proposed rule, 26 Jun 2026)](https://www.federalregister.gov/documents/2026/06/26/2026-12989/modernizing-security-requirements) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Physical Protection of Byproduct Material (final rule, 19 Mar 2013)](https://www.federalregister.gov/documents/2013/03/19/2013-05895/physical-protection-of-byproduct-material) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Power Reactor Security Requirements (final rule, 27 Mar 2009)](https://www.federalregister.gov/documents/2009/03/27/E9-6102/power-reactor-security-requirements) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Reforming and Modernizing the NRC's Radiation Protection Framework (proposed rule, 15 Jul 2026)](https://www.federalregister.gov/documents/2026/07/15/2026-14208/reforming-and-modernizing-the-nrcs-radiation-protection-framework) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Regulatory Guide 5.71 Revision 1, Cyber Security Programs for Nuclear Power Reactors (notice of issuance, 13 Feb 2023)](https://www.federalregister.gov/documents/2023/02/13/2023-02941/cyber-security-programs-for-nuclear-power-reactors) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Risk-Informed, Technology-Inclusive Regulatory Framework for Advanced Reactors (final rule, 30 Mar 2026)](https://www.federalregister.gov/documents/2026/03/30/2026-06048/risk-informed-technology-inclusive-regulatory-framework-for-advanced-reactors) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Risk-Informed, Technology-Inclusive Regulatory Framework for Advanced Reactors (proposed rule, 31 Oct 2024)](https://www.federalregister.gov/documents/2024/10/31/2024-23434/risk-informed-technology-inclusive-regulatory-framework-for-advanced-reactors) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [The Sunset Rule (direct final rule, 3 Dec 2025)](https://www.federalregister.gov/documents/2025/12/03/2025-21784/the-sunset-rule) | Federal Register / U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Generation IV International Forum - Generation IV systems](https://www.gen-4.org/) | Generation IV International Forum | GIF terms of use (summarised only) | manual | — |
| [LiveChart of Nuclides](https://www-nds.iaea.org/relnsd/vcharthtml/VChartHTML.html) | IAEA Nuclear Data Section | IAEA terms of use | manual | Half-lives and decay modes are physical constants recorded from evaluated nuclear data. |
| [International Commission on Radiological Protection](https://www.icrp.org/) | ICRP | Copyrighted (summarised only) | manual | — |
| [ITER Organization](https://www.iter.org/) | ITER Organization | ITER terms of use (summarised only) | manual | — |
| [IPCC Sixth Assessment Report, Working Group III: Mitigation of Climate Change](https://www.ipcc.ch/report/ar6/wg3/) | Intergovernmental Panel on Climate Change | IPCC terms of use | manual | — |
| [IAEA Nuclear Security Series](https://www.iaea.org/resources/nuclear-security-series) | International Atomic Energy Agency | IAEA terms of use (summarised only) | manual | — |
| [IAEA Safety Standards](https://www.iaea.org/resources/safety-standards) | International Atomic Energy Agency | IAEA terms of use (summarised only) | manual | — |
| [International Atomic Energy Agency](https://www.iaea.org/) | International Atomic Energy Agency | IAEA terms of use (summarised only) | manual | — |
| [International Nuclear and Radiological Event Scale (INES)](https://www.iaea.org/resources/databases/international-nuclear-and-radiological-event-scale) | International Atomic Energy Agency | IAEA terms of use | manual | — |
| [Power Reactor Information System (PRIS)](https://pris.iaea.org/PRIS/home.aspx) | International Atomic Energy Agency | IAEA terms of use | manual | — |
| [IEC 62645:2019 publication page](https://webstore.iec.ch/en/publication/32904) | International Electrotechnical Commission | Copyrighted standard (summarised only) | manual | — |
| [ISA/IEC 62443 series](https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards) | International Society of Automation / IEC | Copyrighted standard (summarised only) | manual | — |
| [Congress.gov](https://www.congress.gov/) | Library of Congress | U.S. Government work (public domain) | manual | — |
| [us-atlas (U.S. Census Bureau cartographic boundary files, pre-built TopoJSON)](https://github.com/topojson/us-atlas) | Mike Bostock / U.S. Census Bureau | ISC (data public domain) | bulk_download | — |
| [National Council on Radiation Protection and Measurements](https://ncrponline.org/) | NCRP | Copyrighted (summarised only) | manual | — |
| [Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-61, Incident Response Recommendations](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [SP 800-82 Rev. 3, Guide to Operational Technology (OT) Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final) | National Institute of Standards and Technology | U.S. Government work (public domain) | manual | — |
| [OECD Nuclear Energy Agency](https://www.oecd-nea.org/) | OECD Nuclear Energy Agency | OECD terms and conditions | manual | — |
| [Federal Register](https://www.federalregister.gov/) | Office of the Federal Register | U.S. Government work (public domain) | manual | — |
| [OpenAlex](https://openalex.org/) | OurResearch | CC0 | api | Keyless requests share a small daily budget per IP address; set OPENALEX_API_KEY for reliable use. |
| [Radioactive materials transportation (Hazardous Materials Regulations)](https://www.phmsa.dot.gov/hazmat) | Pipeline and Hazardous Materials Safety Administration | U.S. Government work (public domain) | manual | — |
| Organizations' own official websites | Respective organizations | Facts summarised; no content reproduced | manual | Name, website, headquarters country and broad public description as stated by each organization. No financial figures, plant lists or security information are stored. |
| [Society of Nuclear Medicine and Molecular Imaging](https://snmmi.org/) | SNMMI | Copyrighted (summarised only) | manual | — |
| [ATT&CK for ICS (defensive knowledge base)](https://attack.mitre.org/matrices/ics/) | The MITRE Corporation | MITRE ATT&CK terms of use | manual | — |
| [Quarterly Census of Employment and Wages](https://www.bls.gov/cew/) | U.S. Bureau of Labor Statistics | U.S. Government work (public domain) | api | QCEW Open Data Access CSV slices (data.bls.gov/cew/data/api), no key required. |
| [North American Industry Classification System (2022)](https://www.census.gov/naics/) | U.S. Census Bureau | U.S. Government work (public domain) | manual | — |
| [National Nuclear Security Administration](https://www.energy.gov/nnsa/national-nuclear-security-administration) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Office of Environmental Management](https://www.energy.gov/em/office-environmental-management) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Office of Nuclear Energy](https://www.energy.gov/ne/office-nuclear-energy) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Office of Scientific and Technical Information](https://www.osti.gov/) | U.S. Department of Energy | U.S. Government work (public domain) | manual | — |
| [Advanced Reactor Technologies](https://www.energy.gov/ne/advanced-reactor-technologies) | U.S. Department of Energy Office of Nuclear Energy | U.S. Government work (public domain) | manual | — |
| [U.S. Energy Information Administration Open Data (API v2)](https://www.eia.gov/opendata/) | U.S. Energy Information Administration | U.S. Government work (public domain) | api | API v2. The public DEMO_KEY works for small requests; set ATLAS_EIA_API_KEY (free registration) for regular use. |
| [Protective Action Guides (PAGs)](https://www.epa.gov/radiation/protective-action-guides-pags) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [RadTown radiation education](https://www.epa.gov/radtown) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Radiation Protection](https://www.epa.gov/radiation) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Radon (Rn) - indoor air quality](https://www.epa.gov/radon) | U.S. Environmental Protection Agency | U.S. Government work (public domain) | manual | — |
| [Radiation-Emitting Products](https://www.fda.gov/radiation-emitting-products) | U.S. Food and Drug Administration | U.S. Government work (public domain) | manual | — |
| [U.S. Government Accountability Office reports](https://www.gao.gov/) | U.S. Government Accountability Office | U.S. Government work (public domain) | manual | — |
| [26 U.S.C. 45U, Zero-emission nuclear power production credit](https://www.govinfo.gov/link/uscode/26/45U?link-type=html) | U.S. Government Publishing Office (GovInfo) | U.S. Government work (public domain) | manual | — |
| [42 U.S.C. 2210, Indemnification and limitation of liability (Price-Anderson)](https://www.govinfo.gov/link/uscode/42/2210?link-type=html) | U.S. Government Publishing Office (GovInfo) | U.S. Government work (public domain) | manual | — |
| [Public Law 117-169 (Inflation Reduction Act of 2022)](https://www.govinfo.gov/app/details/PLAW-117publ169) | U.S. Government Publishing Office (GovInfo) | U.S. Government work (public domain) | manual | — |
| [Public Law 118-62, Prohibiting Russian Uranium Imports Act](https://www.govinfo.gov/app/details/PLAW-118publ62) | U.S. Government Publishing Office (GovInfo) | U.S. Government work (public domain) | manual | — |
| [Public Law 118-67 (Division B, ADVANCE Act of 2024)](https://www.govinfo.gov/app/details/PLAW-118publ67) | U.S. Government Publishing Office (GovInfo) | U.S. Government work (public domain) | manual | — |
| [Public Law 119-21 (reconciliation act of 4 July 2025)](https://www.govinfo.gov/app/details/PLAW-119publ21) | U.S. Government Publishing Office (GovInfo) | U.S. Government work (public domain) | manual | — |
| [Electronic Code of Federal Regulations](https://www.ecfr.gov/) | U.S. Government Publishing Office / Office of the Federal Register | U.S. Government work (public domain) | manual | — |
| [Backgrounder on Chernobyl Nuclear Power Plant Accident](https://www.nrc.gov/reading-rm/doc-collections/fact-sheets/chernobyl-bg.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Backgrounder on Fire Protection for Nuclear Power Plants](https://www.nrc.gov/reading-rm/doc-collections/fact-sheets/fire-protection-fs.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Backgrounder on the Three Mile Island Accident](https://www.nrc.gov/reading-rm/doc-collections/fact-sheets/3mile-isle.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Davis-Besse Reactor Vessel Head Degradation](https://www.nrc.gov/reactors/operating/ops-experience/vessel-head-degradation.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC - Cybersecurity](https://www.nrc.gov/security/cybersecurity.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC - Nuclear Materials](https://www.nrc.gov/materials.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC - Nuclear Reactors](https://www.nrc.gov/reactors.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC - Nuclear Security and Safeguards](https://www.nrc.gov/security.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC - Radioactive Waste](https://www.nrc.gov/waste.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Basic References (backgrounders and fact sheets)](https://www.nrc.gov/reading-rm/basic-ref.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Basic References - Glossary](https://www.nrc.gov/reading-rm/basic-ref/glossary.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Cybersecurity](https://www.nrc.gov/security/cybersecurity.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Event Notification Reports](https://www.nrc.gov/reading-rm/doc-collections/event-status/event/) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Governing Legislation](https://www.nrc.gov/about-nrc/governing-laws.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC High-Level Waste Disposal](https://www.nrc.gov/waste/hlw-disposal.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Information Notice 2003-14, Potential Vulnerability of Plant Computer Network to Worm Infection (29 Aug 2003)](https://www.nrc.gov/docs/ML0324/ML032410430.pdf) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Information Notice 2007-15, Effects of Ethernet-based, Non-safety Related Controls on the Safe and Continued Operation of Nuclear Power Stations (17 Apr 2007)](https://www.nrc.gov/docs/ML0710/ML071010303.pdf) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Library and Electronic Reading Room](https://www.nrc.gov/reading-rm.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Low-Level Waste Disposal](https://www.nrc.gov/waste/llw-disposal.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Materials Transportation](https://www.nrc.gov/materials/transportation.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Medical Uses of Nuclear Materials](https://www.nrc.gov/materials/miau/med-use.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [NRC Storage of Spent Nuclear Fuel](https://www.nrc.gov/waste/spent-fuel-storage.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Part 53 - Risk-Informed, Technology-Inclusive Regulatory Framework for Commercial Nuclear Plants](https://www.nrc.gov/reactors/new-reactors/advanced/modernizing/rulemaking/part-53.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Plant-Specific Safety Enhancements After Fukushima](https://www.nrc.gov/reactors/operating/ops-experience/japan-dashboard.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [Reactor Concepts Manual (training material)](https://www.nrc.gov/reading-rm/basic-ref/teachers.html) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [U.S. Nuclear Regulatory Commission](https://www.nrc.gov/) | U.S. Nuclear Regulatory Commission | U.S. Government work (public domain) | manual | — |
| [U.S. Nuclear Waste Technical Review Board](https://www.nwtrb.gov/) | U.S. Nuclear Waste Technical Review Board | U.S. Government work (public domain) | manual | — |
| [United Nations Scientific Committee on the Effects of Atomic Radiation](https://www.unscear.org/) | United Nations | UN terms of use | manual | — |
| [The Chornobyl Accident](https://www.unscear.org/unscear/en/areas-of-work/chernobyl.html) | United Nations Scientific Committee on the Effects of Atomic Radiation | UN terms of use | manual | — |
| [World Nuclear Association information library](https://world-nuclear.org/) | World Nuclear Association | Copyrighted (summarised only) | manual | — |
