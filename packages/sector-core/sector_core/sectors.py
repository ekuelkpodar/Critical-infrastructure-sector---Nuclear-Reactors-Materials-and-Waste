"""The 16 U.S. critical infrastructure sectors and the per-sector configuration object.

Adding a sector to the platform means: add a SectorConfig, add seed files under data/seeds/<sector>/,
and (optionally) sector-specific adapters. Models, API routers and UI shells are shared.
"""
from __future__ import annotations

from dataclasses import dataclass

# (slug, name, Sector Risk Management Agency) as listed by CISA.
SECTORS: list[tuple[str, str, str]] = [
    ("chemical", "Chemical", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("commercial-facilities", "Commercial Facilities", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("communications", "Communications", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("critical-manufacturing", "Critical Manufacturing", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("dams", "Dams", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("defense-industrial-base", "Defense Industrial Base", "Department of Defense"),
    ("emergency-services", "Emergency Services", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("energy", "Energy", "Department of Energy"),
    ("financial-services", "Financial Services", "Department of the Treasury"),
    ("food-and-agriculture", "Food and Agriculture", "Department of Agriculture and Department of Health and Human Services"),
    ("government-services-and-facilities", "Government Services and Facilities", "General Services Administration and Federal Protective Service (DHS)"),
    ("healthcare-and-public-health", "Healthcare and Public Health", "Department of Health and Human Services"),
    ("information-technology", "Information Technology", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("nuclear", "Nuclear Reactors, Materials, and Waste", "Cybersecurity and Infrastructure Security Agency (DHS)"),
    ("transportation-systems", "Transportation Systems", "Department of Homeland Security and Department of Transportation"),
    ("water-and-wastewater", "Water and Wastewater Systems", "Environmental Protection Agency"),
]


@dataclass(frozen=True)
class SectorConfig:
    slug: str
    name: str
    number: int
    classification_roots: tuple[str, ...]   # roots in the statistical classification (NAICS)
    description: str
    sector_source: str = "cisa-sectors"   # source slug for the sector's official description


CHEMICAL = SectorConfig(
    slug="chemical",
    name="Chemical",
    number=1,
    classification_roots=("325",),
    sector_source="cisa-chemical-sector",
    description=(
        "The Chemical Sector manufactures, stores, uses and transports chemicals that other industries and "
        "everyday life depend on. NAICS 325 (Chemical Manufacturing) is its main statistical footprint, but the "
        "critical infrastructure sector is broader: it also includes distribution, storage, transport and end users "
        "that are classified elsewhere in official statistics."
    ),
)

NUCLEAR = SectorConfig(
    slug="nuclear",
    name="Nuclear Reactors, Materials, and Waste",
    number=14,
    classification_roots=("221113",),
    sector_source="cisa-nuclear-sector",
    description=(
        "The Nuclear Reactors, Materials, and Waste Sector covers the nation's commercial nuclear power reactors, "
        "research and test reactors, nuclear fuel cycle facilities, the use of radioactive materials in medicine, "
        "industry and research, the transport of radioactive materials, and the management, storage and disposal of "
        "radioactive waste. NAICS 221113 (Nuclear Electric Power Generation) is only part of its statistical footprint: "
        "fuel cycle, medical, industrial, research and waste activities are classified elsewhere in official statistics."
    ),
)

SECTOR_CONFIGS: dict[str, SectorConfig] = {CHEMICAL.slug: CHEMICAL, NUCLEAR.slug: NUCLEAR}
