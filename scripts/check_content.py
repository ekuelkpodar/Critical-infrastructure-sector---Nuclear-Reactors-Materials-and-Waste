"""Check content YAML against the contract in data/seeds/content/SLUGS.md (no database needed).

Usage: uv run python scripts/check_content.py [file.yaml ...]

Reports: YAML errors, records whose slug is not in the contract, related/threats_addressed/regulations keys
that do not resolve, see_also routes that are not application routes, unknown source slugs, quiz answers
out of range, and records without sources. Exit code 1 if anything is wrong.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "data" / "seeds" / "content"
TABLE_PREFIX = {
    "reactor_designs": "reactor", "fuel_cycle_stages": "fuelcycle", "radionuclides": "isotope", "waste_classes": "waste",
    "applications": "application", "segments": "segment", "safety_controls": "safety", "guidance_topics": "guidance",
    "facility_types": "facility", "materials": "material", "industry_categories": "category", "technologies": "technology",
    "threat_categories": "threat", "security_controls": "control", "regulatory_documents": "regulation", "incidents": "incident",
    "organizations": "org", "learning_courses": "course", "assessment_templates": "assessment", "simulation_models": "simulation",
}
REL_TYPES = {"BELONGS_TO", "CLASSIFIED_AS", "USED_IN", "PRODUCES_CATEGORY", "DEPENDS_ON_CATEGORY", "SUPPLIES_CATEGORY", "RELATED_TO",
             "REGULATED_BY", "GUIDED_BY", "PROTECTED_BY", "MITIGATED_BY", "ASSOCIATED_WITH", "REPORTED_BY", "STUDIED_IN", "DOCUMENTED_IN",
             "LOCATED_IN_REGION"}


def contract() -> tuple[dict[str, set[str]], set[str], set[str]]:
    text = (CONTENT / "SLUGS.md").read_text()
    keys: dict[str, set[str]] = {}
    sections = re.split(r"\n## ", text)
    for sec in sections:
        head, _, body = sec.partition("\n")
        m = re.search(r"prefix `(\w+)`", head)
        if head.startswith("Sectors"):
            prefix = "sector"
        elif m:
            prefix = m.group(1)
        else:
            continue
        body = re.sub(r"\(route [^)]*\)", "", body)
        body = re.sub(r"\([^)]*\)", "", body)
        words = set()
        for line in body.splitlines():
            if line.startswith("module ") or line.startswith("("):
                line = line.split(":", 1)[1] if ":" in line else ""
            elif re.match(r"^[A-Z][\w ]+:", line):
                line = line.split(":", 1)[1]
            words |= {w.strip(" .") for w in re.split(r"[,\s]+", line) if re.fullmatch(r"[a-z0-9][a-z0-9-]*", w.strip(" ."))}
        keys[prefix] = words
    routes_sec = text.split("## Application routes", 1)[1].split("\n## ", 1)[0]
    routes = set(re.findall(r"(/[a-z0-9/-]+)", routes_sec))
    src_sec = text.split("## Core source slugs", 1)[1]
    sources = {w.strip() for w in re.split(r"[,\s]+", src_sec.split("\n", 1)[1]) if re.fullmatch(r"[a-z0-9-]+", w.strip())}
    tax = ROOT / "data" / "seeds" / "taxonomy.yaml"
    if tax.exists():
        keys["industry"] = {str(i["code"]) for i in yaml.safe_load(tax.read_text())["industries"]}
    return keys, routes, sources


DETAIL_ROUTE = {"reactor": "/reactors/", "fuelcycle": "/fuel-cycle/", "isotope": "/isotopes/", "waste": "/waste/", "application": "/applications/",
                "segment": "/segments/", "safety": "/safety/", "facility": "/facilities/", "material": "/materials/", "category": "/ecosystem/",
                "threat": "/cyber/", "control": "/cyber-defense/", "regulation": "/regulations/", "incident": "/incidents/", "org": "/organizations/",
                "course": "/academy/", "technology": "/technology/"}


def main(files: list[str]) -> int:
    keys, routes, core_sources = contract()
    paths = [Path(f) for f in files] or sorted(CONTENT.glob("*.yaml")) + sorted((ROOT / "data" / "synthetic").glob("*.content.yaml"))
    all_sources = set(core_sources)
    docs = []
    problems: list[str] = []
    for p in sorted(CONTENT.glob("*.yaml")) + sorted((ROOT / "data" / "synthetic").glob("*.content.yaml")):
        try:
            d = yaml.safe_load(p.read_text())
            all_sources |= {s["slug"] for s in d.get("sources") or []}
        except Exception:
            pass
    detail_routes = set()
    for prefix, base in DETAIL_ROUTE.items():
        detail_routes |= {base + s for s in keys.get(prefix, set())}
    for mod, base in (("physical-security", "/physical-security/"), ("emergency-preparedness", "/emergency/"), ("resilience", "/resilience/"),
                      ("radiation-protection", "/radiation-protection/"), ("environment", "/environment/"), ("waste-governance", "/waste-governance/")):
        detail_routes |= {base + s for s in keys.get("guidance", set())}
    detail_routes |= {"/emerging-tech/" + s for s in keys.get("technology", set())}
    for p in paths:
        try:
            d = yaml.safe_load(p.read_text())
        except Exception as exc:
            problems.append(f"{p.name}: YAML error {exc}")
            continue
        table = d.get("table")
        prefix = TABLE_PREFIX.get(table)
        if prefix is None:
            problems.append(f"{p.name}: unknown table {table!r}")
            continue
        seen = set()
        for it in d.get("items") or []:
            slug = it.get("slug")
            where = f"{p.name}:{slug}"
            if slug in seen:
                problems.append(f"{where}: duplicate slug")
            seen.add(slug)
            if slug not in keys.get(prefix, set()):
                problems.append(f"{where}: slug not in SLUGS.md for prefix {prefix}")
            if not it.get("name") or not it.get("summary"):
                problems.append(f"{where}: missing name or summary")
            srcs = it.get("sources") or []
            if not srcs:
                problems.append(f"{where}: no sources")
            for s in srcs:
                if s not in all_sources:
                    problems.append(f"{where}: unknown source {s}")
            refs = []
            for r in it.get("related") or []:
                parts = str(r).split(None, 1)
                if len(parts) == 2 and parts[0] in REL_TYPES:
                    refs.append(parts[1])
                elif len(parts) == 2:
                    problems.append(f"{where}: bad relationship type in {r!r}")
                else:
                    refs.append(parts[0])
            det = it.get("details") or {}
            refs += [f"threat:{t}" for t in det.get("threats_addressed") or []]
            refs += [f"regulation:{t}" for t in det.get("regulations") or []]
            for ref in refs:
                pf, _, sl = ref.partition(":")
                if sl not in keys.get(pf, set()):
                    problems.append(f"{where}: unresolved key {ref}")
            if table == "learning_courses":
                for s in det.get("further_reading") or []:
                    if s not in all_sources:
                        problems.append(f"{where}: unknown further_reading source {s}")
                for mod in it.get("modules") or []:
                    for r in mod.get("see_also") or []:
                        if r not in routes and r not in detail_routes:
                            problems.append(f"{where}/{mod.get('slug')}: unknown see_also route {r}")
                for q in it.get("quiz") or []:
                    if not (0 <= int(q["answer"]) < len(q["options"])):
                        problems.append(f"{where}: quiz answer out of range in {q['q'][:40]!r}")
        docs.append(p.name)
    for x in problems:
        print(x)
    print(f"checked {len(docs)} file(s): {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
