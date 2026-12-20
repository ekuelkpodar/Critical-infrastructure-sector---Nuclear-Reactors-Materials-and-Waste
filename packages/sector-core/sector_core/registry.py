"""Registry describing each content table: its model, knowledge-graph prefix/type and public route.

A new sector reuses this registry unchanged; a new *kind* of content is one entry here plus one YAML file.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from . import models as m


@dataclass(frozen=True)
class ContentType:
    table: str
    model: type
    prefix: str
    node_type: str          # knowledge-graph entity type
    label: str              # human label (singular)
    route: str              # public route template, {slug} substituted
    columns: tuple[str, ...] = ()        # top-level YAML fields stored as real columns
    extras: tuple[str, ...] = ()         # top-level YAML fields stored in `extra`
    children: tuple[str, ...] = field(default=())  # nested collections handled by the loader

    def route_for(self, record: Any) -> str:
        if self.table == "guidance_topics":
            return f"{GUIDANCE_MODULE_ROUTES.get(record.module, '/resilience')}/{record.slug}"
        if self.table == "technologies" and (record.category or "") == "Emerging technologies":
            return f"/emerging-tech/{record.slug}"
        if self.table == "segments" and record.slug in SEGMENT_ROUTES:
            return SEGMENT_ROUTES[record.slug]
        return self.route.format(slug=record.slug)


# Guidance topics are one table rendered by several modules.
GUIDANCE_MODULE_ROUTES = {
    "physical-security": "/physical-security", "emergency-preparedness": "/emergency", "resilience": "/resilience",
    "radiation-protection": "/radiation-protection", "environment": "/environment", "waste-governance": "/waste-governance",
}
# Segment profiles that have a dedicated module page.
SEGMENT_ROUTES = {"nuclear-medicine": "/medicine", "industrial-applications": "/industrial", "scientific-research": "/science",
                  "fertilizers": "/fertilizer"}


CONTENT_TYPES: dict[str, ContentType] = {c.table: c for c in [
    ContentType("technologies", m.Technology, "technology", "Technology", "Technology", "/technology/{slug}"),
    ContentType("threat_categories", m.ThreatCategory, "threat", "HazardCategory", "Threat category", "/cyber/{slug}"),
    ContentType("security_controls", m.SecurityControl, "control", "SecurityControl", "Security control", "/cyber-defense/{slug}"),
    ContentType("safety_controls", m.SafetyControl, "safety", "SafetyControl", "Nuclear safety topic", "/safety/{slug}"),
    ContentType("guidance_topics", m.GuidanceTopic, "guidance", "SafetyControl", "Guidance topic", "/resilience/{slug}", columns=("module",)),
    ContentType("facility_types", m.FacilityType, "facility", "FacilityType", "Facility type", "/facilities/{slug}"),
    ContentType("regulatory_documents", m.RegulatoryDocument, "regulation", "Regulation", "Regulation or standard", "/regulations/{slug}",
                columns=("issuing_authority", "jurisdiction", "doc_type", "publication_date", "revision_date", "effective_date", "legal_status", "official_url"),
                children=("versions",)),
    ContentType("incidents", m.Incident, "incident", "Incident", "Incident", "/incidents/{slug}",
                columns=("date", "incident_category", "investigation_status", "official_url"), children=("lessons",)),
    ContentType("chemical_families", m.ChemicalFamily, "family", "ChemicalFamily", "Chemical family", "/chemicals?family={slug}"),
    ContentType("chemicals", m.Chemical, "chemical", "Chemical", "Chemical", "/chemicals/{slug}",
                columns=("iupac_name", "synonyms", "cas", "pubchem_cid", "families")),
    ContentType("materials", m.Material, "material", "Material", "Nuclear material", "/materials/{slug}"),
    ContentType("reactor_designs", m.ReactorDesign, "reactor", "ReactorDesign", "Reactor design", "/reactors/{slug}",
                columns=("generation", "coolant", "moderator", "fuel", "deployment_status")),
    ContentType("fuel_cycle_stages", m.FuelCycleStage, "fuelcycle", "FuelCycleStage", "Fuel cycle stage", "/fuel-cycle/{slug}",
                columns=("stage_order", "phase")),
    ContentType("radionuclides", m.Radionuclide, "isotope", "Radionuclide", "Radionuclide", "/isotopes/{slug}",
                columns=("symbol", "element", "mass_number", "half_life", "half_life_seconds", "decay_modes", "origin")),
    ContentType("waste_classes", m.WasteClass, "waste", "WasteClass", "Waste class", "/waste/{slug}", columns=("jurisdiction", "classification_basis")),
    ContentType("applications", m.Application, "application", "Application", "Application", "/applications/{slug}", columns=("domain",)),
    ContentType("segments", m.Segment, "segment", "IndustrySubsector", "Industry segment", "/segments/{slug}", extras=("naics",)),
    ContentType("organizations", m.Organization, "org", "Organization", "Organization", "/organizations/{slug}",
                columns=("website", "hq_country", "org_type"), extras=("parent",)),
    ContentType("industry_categories", m.IndustryCategory, "category", "Industry", "Ecosystem category", "/ecosystem/{slug}", children=("crosswalk",)),
    ContentType("learning_courses", m.LearningCourse, "course", "LearningModule", "Course", "/academy/{slug}",
                columns=("level",), children=("modules", "quiz")),
    ContentType("simulation_models", m.SimulationModel, "simulation", "LearningModule", "Simulation model", "/simulation?model={slug}"),
    ContentType("assessment_templates", m.AssessmentTemplate, "assessment", "LearningModule", "Assessment template", "/assessment"),
    ContentType("products", m.Product, "product", "Product", "Product family", "/chemicals"),
    ContentType("hazard_categories", m.HazardCategory, "hazard", "HazardCategory", "Hazard category", "/process-safety"),
    ContentType("organization_categories", m.OrganizationCategory, "orgcat", "Organization", "Organization category", "/organizations?type={slug}"),
]}

PREFIX_TO_TYPE: dict[str, ContentType] = {c.prefix: c for c in CONTENT_TYPES.values()}

REL_TYPES = (
    "BELONGS_TO", "CLASSIFIED_AS", "USED_IN", "PRODUCES_CATEGORY", "DEPENDS_ON_CATEGORY", "SUPPLIES_CATEGORY",
    "RELATED_TO", "REGULATED_BY", "GUIDED_BY", "PROTECTED_BY", "MITIGATED_BY", "ASSOCIATED_WITH", "REPORTED_BY",
    "STUDIED_IN", "DOCUMENTED_IN", "LOCATED_IN_REGION",
)

ENTITY_TYPES = (
    "CriticalInfrastructureSector", "Industry", "IndustrySubsector", "Chemical", "ChemicalFamily", "Material", "Product",
    "RawMaterial", "FacilityType", "Organization", "Technology", "IndustrialProcessCategory", "GeographicRegion",
    "EconomicIndicator", "Dataset", "Regulation", "Standard", "HazardCategory", "SecurityControl", "SafetyControl",
    "Incident", "ResearchPaper", "LearningModule", "Source", "Observation",
    "ReactorDesign", "FuelCycleStage", "Radionuclide", "WasteClass", "Application",
)


def parse_related(entry: str) -> tuple[str, str]:
    """'GUIDED_BY regulation:nist-csf-2' -> ('GUIDED_BY', 'regulation:nist-csf-2')."""
    parts = entry.strip().split(None, 1)
    if len(parts) == 2 and parts[0] in REL_TYPES:
        return parts[0], parts[1].strip()
    return "RELATED_TO", entry.strip()
