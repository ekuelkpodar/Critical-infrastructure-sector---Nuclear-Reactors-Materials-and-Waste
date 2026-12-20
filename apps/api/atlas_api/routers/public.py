"""Public read-only endpoints. Everything here passes the server-side disclosure filter."""
from __future__ import annotations

import csv
import io
from collections import Counter, defaultdict
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import func, or_, select

from atlas_analytics import observations as obs
from atlas_research.index import get_index
from sector_core import models as m
from sector_core.disclosure import public_filter, scrub
from sector_core.registry import CONTENT_TYPES, PREFIX_TO_TYPE, parse_related
from sector_core.settings import get_settings

from ..deps import Db

router = APIRouter()


# ----------------------------------------------------------------------------- helpers
def _sources(db, slugs: list[str]) -> list[dict]:
    if not slugs:
        return []
    rows = {s.slug: s for s in db.scalars(select(m.Source).where(m.Source.slug.in_(slugs)))}
    return [{"slug": s, "name": rows[s].name, "publisher": rows[s].publisher, "url": rows[s].url or None, "license": rows[s].license}
            for s in slugs if s in rows]


def _node_lookup(db, keys: list[str]) -> dict[str, m.KnowledgeGraphNode]:
    if not keys:
        return {}
    return {n.key: n for n in db.scalars(select(m.KnowledgeGraphNode).where(m.KnowledgeGraphNode.key.in_(keys), public_filter(m.KnowledgeGraphNode)))}


def _list_item(ct, rec) -> dict:
    d = {"slug": rec.slug, "name": rec.name, "category": rec.category, "summary": rec.summary, "route": ct.route_for(rec),
         "classification": rec.classification, "last_verified": rec.last_verified.isoformat() if rec.last_verified else None}
    for col in ct.columns:
        d[col] = getattr(rec, col)
    if ct.table == "chemicals":
        d.update(molecular_formula=rec.molecular_formula, molecular_weight=rec.molecular_weight, has_structure=rec.structure_kind is not None)
    if ct.table == "technologies":
        d["layer"] = (rec.details or {}).get("layer")
    if ct.table == "security_controls":
        d["csf_function"] = (rec.details or {}).get("csf_function")
        d["threats_addressed"] = (rec.details or {}).get("threats_addressed") or []
    if ct.table == "segments":
        d["naics"] = (rec.extra or {}).get("naics") or []
    if ct.table == "learning_courses":
        d["lessons"] = len(rec.modules)
        d["questions"] = len(rec.quizzes)
    if ct.table == "organizations":
        d["parent"] = rec.parent_slug
    return d


# ----------------------------------------------------------------------------- generic content
@router.get("/content/{table}", tags=["content"])
def list_content(table: str, db: Db, q: str | None = None, category: str | None = None, module: str | None = None,
                 family: str | None = None, doc_type: str | None = None) -> dict:
    ct = CONTENT_TYPES.get(table)
    if ct is None:
        raise HTTPException(404, "Unknown content type")
    query = select(ct.model).where(public_filter(ct.model)).order_by(ct.model.id)
    if category:
        query = query.where(ct.model.category == category)
    if module and hasattr(ct.model, "module"):
        query = query.where(ct.model.module == module)
    if doc_type and hasattr(ct.model, "doc_type"):
        query = query.where(ct.model.doc_type == doc_type)
    if q:
        like = f"%{q.lower()}%"
        conds = [func.lower(ct.model.name).like(like), func.lower(ct.model.summary).like(like)]
        if table == "chemicals":
            conds += [ct.model.cas.like(like), func.lower(ct.model.molecular_formula).like(like), func.lower(ct.model.iupac_name).like(like)]
        query = query.where(or_(*conds))
    rows = list(db.scalars(query))
    if family and table == "chemicals":
        rows = [r for r in rows if family in (r.families or [])]
    if q and table == "chemicals":
        ql = q.lower()
        extra = [r for r in db.scalars(select(ct.model).where(public_filter(ct.model))) if r not in rows and any(ql in s.lower() for s in (r.synonyms or []))]
        rows += [r for r in extra if not family or family in (r.families or [])]
    cats = Counter(r.category for r in db.scalars(select(ct.model).where(public_filter(ct.model))) if r.category)
    return {"type": table, "label": ct.label, "count": len(rows), "categories": [{"name": k, "count": v} for k, v in cats.items()],
            "items": [_list_item(ct, r) for r in rows]}


@router.get("/content/{table}/{slug}", tags=["content"])
def get_content(table: str, slug: str, db: Db) -> dict:
    ct = CONTENT_TYPES.get(table)
    if ct is None:
        raise HTTPException(404, "Unknown content type")
    rec = db.scalar(select(ct.model).where(ct.model.slug == slug, public_filter(ct.model)))
    if rec is None:
        raise HTTPException(404, "Not found")
    key = f"{ct.prefix}:{slug}"
    out = _list_item(ct, rec) | {"key": key, "type": table, "type_label": ct.label, "details": rec.details or {}, "sources": _sources(db, rec.source_refs or [])}
    # Related entities come from the knowledge graph (both directions), so they always resolve to real, public records.
    edges = list(db.scalars(select(m.KnowledgeGraphEdge).where(
        or_(m.KnowledgeGraphEdge.source_key == key, m.KnowledgeGraphEdge.target_key == key), public_filter(m.KnowledgeGraphEdge))))
    others = [e.target_key if e.source_key == key else e.source_key for e in edges]
    nodes = _node_lookup(db, others)
    related = []
    for e in edges:
        other = e.target_key if e.source_key == key else e.source_key
        n = nodes.get(other)
        if n is None or n.type == "Source":
            continue
        related.append({"key": other, "label": n.label, "type": n.type, "route": n.route, "rel": e.rel_type,
                        "direction": "out" if e.source_key == key else "in", "confidence": e.confidence})
    out["related"] = related
    if table == "regulatory_documents":
        out["versions"] = [{"label": v.label, "date": v.date, "change_summary": v.change_summary} for v in rec.versions]
    elif table == "incidents":
        out["lessons"] = [{"lesson": l.lesson, "kind": l.kind, "evidence_status": l.evidence_status} for l in rec.lessons]
    elif table == "learning_courses":
        out["modules"] = [{"slug": x.slug, "title": x.title, "body": x.body, "key_terms": x.key_terms, "see_also": x.see_also} for x in rec.modules]
        out["quiz"] = [{"id": x.id, "question": x.question, "options": x.options} for x in rec.quizzes]  # answers are checked server-side
    elif table == "chemicals":
        out.update(inchikey=rec.inchikey, structure_kind=rec.structure_kind, properties_source=rec.properties_source,
                   properties_retrieved=rec.properties_retrieved.isoformat() if rec.properties_retrieved else None,
                   identifiers=[{"system": i.system, "value": i.value, "source": i.source_slug} for i in rec.identifiers])
        fams = {f.slug: f.name for f in db.scalars(select(m.ChemicalFamily))}
        out["family_names"] = [{"slug": f, "name": fams.get(f, f)} for f in rec.families or []]
    elif table == "industry_categories":
        out["crosswalk"] = [{"system": c.system, "code": c.code, "title": c.title, "note": c.note}
                            for c in db.scalars(select(m.IndustryClassification).where(m.IndustryClassification.industry_category_id == rec.id))]
    elif table == "segments":
        out["naics"] = (rec.extra or {}).get("naics") or []
    return scrub(out)


@router.post("/courses/{slug}/check", tags=["content"])
def check_quiz(slug: str, answers: dict[str, int], db: Db) -> dict:
    """Score a quiz attempt. Nothing is stored: guest progress lives in the browser."""
    course = db.scalar(select(m.LearningCourse).where(m.LearningCourse.slug == slug, public_filter(m.LearningCourse)))
    if course is None:
        raise HTTPException(404, "Not found")
    results, correct = [], 0
    for q in course.quizzes:
        chosen = answers.get(str(q.id))
        ok = chosen == q.answer_index
        correct += ok
        results.append({"id": q.id, "chosen": chosen, "correct": ok, "answer_index": q.answer_index, "explanation": q.explanation})
    total = len(course.quizzes)
    return {"course": slug, "correct": correct, "total": total, "passed": total > 0 and correct / total >= 0.7, "results": results}


# ----------------------------------------------------------------------------- overview
NUC = "energy_source:nuclear"
ALL = "energy_source:all"
FLEET = "fleet:us-nuclear"
QCEW_PRIVATE = "naics:221113:private"
MIX_SOURCES = ["nuclear", "coal", "natural-gas", "hydro", "wind", "solar", "petroleum"]


@router.get("/overview", tags=["statistics"])
def overview(db: Db) -> dict:
    regions = obs.region_names(db)
    sector = db.scalar(select(m.Sector).where(m.Sector.is_primary.is_(True)))

    def kpi(id_: str, label: str, metric: str, entity: str, *, region: str = "US", dataset: str | None = None, period_type: str | None = "year",
            group: str = "Electricity", note: str | None = None):
        o = obs.latest(db, metric, entity, region=region, dataset=dataset, period_type=period_type)
        if o is None:
            return None
        return {"id": id_, "label": label, "group": group, "note": note, "observation": obs.full(o, regions)}

    specs = [
        ("us-nuclear-generation", "U.S. nuclear net generation", "net-generation", NUC, dict(dataset="eia-generation",
         note="Latest complete calendar year reported by EIA (all sectors).")),
        ("us-nuclear-share", "Nuclear share of U.S. generation", "nuclear-share-of-generation", NUC, dict(dataset="eia-generation",
         note="Computed by the Atlas as nuclear net generation divided by net generation from all sources, both from EIA.")),
        ("us-nuclear-capacity", "U.S. nuclear net summer capacity", "net-summer-capacity", NUC, dict(dataset="eia-nuclear-capacity")),
        ("us-monthly-generation", "Latest monthly nuclear generation", "net-generation", NUC, dict(dataset="eia-generation", period_type="month",
         note="Monthly values for recent months are preliminary and revised by EIA.")),
        ("fleet-outage", "Fleet capacity in outage (monthly mean)", "fleet-outage-percent", FLEET, dict(dataset="eia-nuclear-outages", period_type="month",
         group="Fleet", note="Average share of fleet capacity offline for any reason (refuelling, maintenance or unplanned), from EIA's daily outage data.")),
        ("qcew-employment", "Employment in nuclear electric power generation (private)", "employment", QCEW_PRIVATE, dict(dataset="bls-qcew-nuclear",
         group="Workforce", note="BLS QCEW annual average, NAICS 221113, private ownership. Federally owned plants are reported separately.")),
        ("qcew-pay", "Average annual pay (private, NAICS 221113)", "average-annual-pay", QCEW_PRIVATE, dict(dataset="bls-qcew-nuclear", group="Workforce")),
        ("qcew-estab", "Establishments (private, NAICS 221113)", "establishments", QCEW_PRIVATE, dict(dataset="bls-qcew-nuclear", group="Workforce",
         note="A QCEW establishment is a reporting unit, not a power plant count.")),
        ("world-share", "Nuclear share of world electricity", "international-nuclear-share", NUC, dict(region="W-WORLD", dataset="ember-global-nuclear",
         group="International")),
        ("world-generation", "World nuclear generation", "international-nuclear-generation", NUC, dict(region="W-WORLD", dataset="ember-global-nuclear",
         group="International")),
    ]
    kpis = [k for k in (kpi(i, l, mt, e, **kw) for i, l, mt, e, kw in specs) if k]

    not_available = [
        {"label": "Number of operating reactors and unit-level data", "reason": "Not stored by design: the Atlas publishes no facility- or unit-level data. The NRC and IAEA PRIS list reactors.", "source": "nrc-reactors"},
        {"label": "Spent fuel inventories", "reason": "Not stored by design: inventories by site are excluded from public outputs. National totals are published by DOE and GAO but have not been transcribed.", "source": "doe-ne"},
        {"label": "Medical isotope procedure volumes", "reason": "No open, regularly updated national series has been identified; SNMMI and OECD-NEA publish periodic estimates that are not ingested.", "source": "snmmi"},
        {"label": "Uranium purchases and enrichment services by origin", "reason": "EIA's Uranium Marketing Annual Report is not yet ingested.", "source": "eia"},
        {"label": "Radioactive materials licences by state", "reason": "Not ingested. The NRC and Agreement States publish licensee counts in different formats.", "source": "nrc-materials"},
    ]

    dims = obs.distinct_dimensions(db)
    years = sorted({d["period"][:4] for d in dims if d["period"][:4].isdigit()})
    datasets = []
    for ds in db.scalars(select(m.Dataset).order_by(m.Dataset.name)):
        pub = [v for v in ds.versions if v.status == "published"]
        latest = pub[-1] if pub else None
        datasets.append({"slug": ds.slug, "name": ds.name, "source": ds.source.name, "loaded": latest is not None,
                         "retrieved_at": latest.retrieved_at.isoformat() if latest else None, "row_count": latest.row_count if latest else None,
                         "update_frequency": ds.update_frequency})
    counts = {t: db.scalar(select(func.count()).select_from(CONTENT_TYPES[t].model).where(public_filter(CONTENT_TYPES[t].model))) or 0
              for t in ("reactor_designs", "radionuclides", "applications", "regulatory_documents", "learning_courses")}
    return {
        "sector": {"slug": sector.slug, "name": sector.name, "number": sector.number, "description": sector.description, "srma": sector.srma,
                   "sources": _sources(db, ["cisa-nuclear-sector", "cisa-sectors"])},
        "kpis": kpis, "not_available": not_available,
        "coverage": {
            "observations": sum(d["n"] for d in dims), "first_year": years[0] if years else None, "last_year": years[-1] if years else None,
            "datasets_loaded": sum(1 for d in datasets if d["loaded"]), "datasets_registered": len(datasets),
            "reactor_designs": counts["reactor_designs"], "radionuclides": counts["radionuclides"], "applications": counts["applications"],
            "regulations": counts["regulatory_documents"], "courses": counts["learning_courses"],
            "industry_categories": db.scalar(select(func.count()).select_from(m.Industry)) or 0,
        },
        "datasets": datasets,
    }


# ----------------------------------------------------------------------------- electricity generation
def _series(rows: list[m.StatisticalObservation]) -> list[dict]:
    return [{"period": r.period, "value": r.value, "suppression_status": r.suppression_status, "quality_flag": r.quality_flag, "note": r.note} for r in rows]


@router.get("/generation", tags=["statistics"])
def generation(db: Db, region: str = "US") -> dict:
    """Net generation by energy source (annual), nuclear monthly series and state comparison, all from EIA."""
    regions = obs.region_names(db)
    r = regions.get(region)
    if r is None or r.level not in ("state", "nation") or region.startswith("C-"):
        raise HTTPException(404, "Unknown region")
    annual = obs.fetch(db, metric="net-generation", region=region, dataset="eia-generation", period_type="year")
    if not annual:
        raise HTTPException(404, "No data for this region")
    mix: dict[str, list] = defaultdict(list)
    labels: dict[str, str] = {}
    for o in annual:
        k = o.entity_key.split(":", 1)[1]
        mix[k].append(o)
        labels[k] = o.entity_label
    share = obs.fetch(db, metric="nuclear-share-of-generation", region=region, dataset="eia-generation", period_type="year")
    monthly = obs.fetch(db, metric="net-generation", entity_key=NUC, region=region, dataset="eia-generation", period_type="month")
    capacity = obs.fetch(db, metric="net-summer-capacity", entity_key=NUC, region=region, dataset="eia-nuclear-capacity")
    # State comparison for the latest complete year.
    latest_share = obs.latest(db, "nuclear-share-of-generation", NUC, region="US", dataset="eia-generation", period_type="year")
    states = []
    if latest_share is not None:
        yr = latest_share.period
        gen = {o.region_code: o for o in obs.fetch(db, metric="net-generation", entity_key=NUC, period=yr, dataset="eia-generation", region_level="state")}
        for o in obs.fetch(db, metric="nuclear-share-of-generation", period=yr, dataset="eia-generation", region_level="state"):
            g = gen.get(o.region_code)
            states.append({"code": o.region_code, "abbrev": regions[o.region_code].abbrev, "name": regions[o.region_code].name,
                           "share": o.value, "generation": g.value if g else None, "suppression_status": o.suppression_status})
        states.sort(key=lambda x: (x["share"] is None, -(x["share"] or 0)))
    sample = annual[0]
    return {
        "region": {"code": r.code, "name": r.name, "level": r.level},
        "mix": [{"key": k, "label": labels[k], "series": _series(mix[k])} for k in ["all"] + MIX_SOURCES if k in mix],
        "nuclear_share": _series(share), "monthly_nuclear": _series(monthly), "capacity": _series(capacity),
        "states": states, "states_period": latest_share.period if latest_share else None,
        "provenance": {"generation": obs.provenance(sample) | {"metric": None},
                       "capacity": obs.provenance(capacity[0]) | {"metric": None} if capacity else None},
        "units": {"generation": "GWh", "share": "percent", "capacity": "MW"},
        "note": "State totals cover all sectors (utilities, independent power producers, commercial and industrial). States with no nuclear generation have no nuclear rows: they show as not available, not zero. Solar is utility-scale only.",
        "sources": _sources(db, ["eia"]),
    }


@router.get("/fleet", tags=["statistics"])
def fleet(db: Db) -> dict:
    """Monthly fleet capacity and capacity in outage, aggregated by EIA from daily reports (no unit-level data)."""
    rows = {k: obs.fetch(db, metric=k, entity_key=FLEET, region="US", dataset="eia-nuclear-outages") for k in ("fleet-capacity", "fleet-outage-capacity", "fleet-outage-percent")}
    if not rows["fleet-outage-percent"]:
        raise HTTPException(404, "Outage data not loaded")
    pct = rows["fleet-outage-percent"]
    by_month: dict[str, list[float]] = defaultdict(list)
    for o in pct:
        if o.value is not None:
            by_month[o.period[5:7]].append(o.value)
    seasonal = [{"month": mth, "mean": round(sum(v) / len(v), 2), "years": len(v)} for mth, v in sorted(by_month.items())]
    return {"series": {k: _series(v) for k, v in rows.items()}, "seasonal_profile": seasonal,
            "provenance": obs.provenance(pct[0]) | {"metric": None},
            "note": "Outages include planned refuelling and maintenance as well as unplanned events; spring and autumn peaks reflect scheduled refuelling. Months with fewer than 20 daily reports are shown as not available.",
            "sources": _sources(db, ["eia"])}


@router.get("/international", tags=["statistics"])
def international(db: Db, metric: str = Query("international-nuclear-share", pattern="^international-nuclear-(share|generation|capacity)$"),
                  period: str | None = None) -> dict:
    regions = obs.region_names(db)
    rows = obs.fetch(db, metric=metric, entity_key=NUC, dataset="ember-global-nuclear")
    if not rows:
        raise HTTPException(404, "International data not loaded")
    periods = sorted({o.period for o in rows})
    use = period or next((p for p in reversed(periods) if sum(1 for o in rows if o.period == p and o.value is not None and o.region_code.startswith("C-")) >= 20), periods[-1])
    countries, aggregates, history = [], [], defaultdict(list)
    for o in rows:
        name = regions[o.region_code].name
        if o.region_code.startswith("W-"):
            history[o.region_code].append({"period": o.period, "value": o.value, "suppression_status": o.suppression_status})
        if o.period != use:
            continue
        item = {"code": o.region_code, "name": name, "value": o.value, "suppression_status": o.suppression_status}
        (aggregates if o.region_code.startswith("W-") else countries).append(item)
    countries.sort(key=lambda x: (x["value"] is None, -(x["value"] or 0)))
    return {"metric": obs.provenance(rows[0])["metric"], "period": use, "periods": periods, "countries": countries, "aggregates": aggregates,
            "history": [{"code": k, "name": regions[k].name, "series": v} for k, v in history.items()],
            "us_series": [{"period": o.period, "value": o.value, "suppression_status": o.suppression_status} for o in rows if o.region_code == "US"],
            "provenance": obs.provenance(rows[0]) | {"metric": None},
            "note": "Countries are those with nuclear generation in Ember's yearly dataset. Ember harmonises national statistics, so U.S. values differ slightly from EIA's. Use EIA figures (Generation page) for U.S. analysis.",
            "sources": _sources(db, ["ember", "iaea-pris"])}


@router.get("/isotopes/{slug}/decay", tags=["content"])
def isotope_decay(slug: str, db: Db, half_lives: float = Query(6, ge=1, le=12), points: int = Query(121, ge=11, le=401)) -> dict:
    """Fraction of a radionuclide remaining over time: N/N0 = 2^(-t/T½). Pure physics from the recorded half-life."""
    rec = db.scalar(select(m.Radionuclide).where(m.Radionuclide.slug == slug, public_filter(m.Radionuclide)))
    if rec is None:
        raise HTTPException(404, "Not found")
    if not rec.half_life_seconds:
        return {"slug": slug, "name": rec.name, "half_life": rec.half_life, "available": False, "points": []}
    T = rec.half_life_seconds
    unit, scale = next(((u, s) for u, s in (("years", 31_557_600.0), ("days", 86_400.0), ("hours", 3600.0), ("minutes", 60.0), ("seconds", 1.0)) if T >= s * 1.5), ("seconds", 1.0))
    xs = [half_lives * T * i / (points - 1) for i in range(points)]
    return {"slug": slug, "name": rec.name, "symbol": rec.symbol, "half_life": rec.half_life, "half_life_seconds": T, "available": True,
            "time_unit": unit, "points": [{"t": round(x / scale, 6), "fraction": round(2 ** (-x / T), 6)} for x in xs],
            "method": "Exponential decay law N(t) = N0 · 2^(−t/T½), computed from the half-life in the record (NNDC / IAEA LiveChart). Daughter products are not modelled."}


# ----------------------------------------------------------------------------- observations
@router.get("/metrics", tags=["statistics"])
def metrics(db: Db) -> dict:
    dims = obs.distinct_dimensions(db)
    by_metric: dict[str, dict[str, Any]] = {}
    for d in dims:
        e = by_metric.setdefault(d["metric"], {"entities": {}, "levels": set(), "periods": set(), "n": 0})
        e["entities"][d["entity_key"]] = d["entity_label"]
        e["levels"].add(d["level"]); e["periods"].add(d["period"]); e["n"] += d["n"]
    out = []
    for mt in db.scalars(select(m.Metric).order_by(m.Metric.domain, m.Metric.name)):
        e = by_metric.get(mt.slug)
        out.append({"slug": mt.slug, "name": mt.name, "definition": mt.definition, "unit": mt.unit, "domain": mt.domain,
                    "methodology": mt.methodology, "limitations": mt.limitations, "observations": e["n"] if e else 0,
                    "entities": [{"key": k, "label": v} for k, v in sorted(e["entities"].items())] if e else [],
                    "levels": sorted(e["levels"]) if e else [], "periods": sorted(e["periods"]) if e else []})
    return {"metrics": out}


@router.get("/observations", tags=["statistics"])
def observations(db: Db, metric: str | None = None, entity: str | None = None, region: str | None = None, level: str | None = None,
                 period: str | None = None, dataset: str | None = None, domain: str | None = None, version: int | None = None,
                 format: str = Query("json", pattern="^(json|csv)$"), limit: int = Query(2000, ge=1, le=20000)) -> Any:
    rows = obs.fetch(db, limit=limit, metric=metric, entity_key=entity, region=region, region_level=level, period=period,
                     dataset=dataset, domain=domain, version_id=version)
    regions = obs.region_names(db)
    if format == "csv":
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["metric", "metric_definition", "entity_key", "entity_label", "region_code", "region_name", "period", "value", "unit",
                    "suppression_status", "quality_flag", "coverage", "note", "source", "source_url", "dataset", "dataset_version", "retrieved_at",
                    "last_verified", "methodology", "limitations"])
        for o in rows:
            v, ds = o.dataset_version, o.dataset_version.dataset
            # An empty value cell means "missing/suppressed" (see suppression_status). It is never written as 0.
            w.writerow([o.metric.slug, o.metric.definition, o.entity_key, o.entity_label, o.region_code, regions[o.region_code].name, o.period,
                        "" if o.value is None else repr(o.value) if o.value != int(o.value) else int(o.value), o.unit, o.suppression_status,
                        o.quality_flag or "", o.coverage or "", o.note or "", o.source.name, o.source.url or "", ds.slug, v.version_label,
                        v.retrieved_at.isoformat(), v.verified_at.isoformat() if v.verified_at else "", ds.methodology or "", ds.limitations or ""])
        name = "-".join(filter(None, ["atlas", metric, entity.replace(":", "") if entity else None, period])) or "atlas-observations"
        return Response(buf.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{name}.csv"'})
    prov: dict[str, dict] = {}
    for o in rows:
        prov.setdefault(o.dataset_version.dataset.slug, obs.provenance(o) | {"metric": None})
    return {"count": len(rows), "truncated": len(rows) == limit, "rows": [obs.compact(o) | {"region_name": regions[o.region_code].name} for o in rows],
            "provenance": prov}


@router.get("/observations/{obs_id}", tags=["statistics"])
def observation(obs_id: int, db: Db) -> dict:
    o = db.scalar(select(m.StatisticalObservation).where(m.StatisticalObservation.id == obs_id, public_filter(m.StatisticalObservation)))
    if o is None or o.dataset_version.status != "published":
        raise HTTPException(404, "Not found")
    return obs.full(o, obs.region_names(db))


# ----------------------------------------------------------------------------- industries
@router.get("/industries", tags=["taxonomy"])
def industries(db: Db) -> dict:
    latest = obs.latest(db, "establishments", QCEW_PRIVATE, dataset="bls-qcew-nuclear")
    rows = list(db.scalars(select(m.Industry).order_by(m.Industry.code)))
    cats = list(db.scalars(select(m.IndustryCategory).where(public_filter(m.IndustryCategory)).order_by(m.IndustryCategory.id)))
    cw = defaultdict(list)
    for c in db.scalars(select(m.IndustryClassification)):
        cw[c.industry_category_id].append({"system": c.system, "code": c.code, "title": c.title, "note": c.note})
    est = {"221113": latest.value} if latest is not None else {}
    return {
        "classification_system": rows[0].classification_system if rows else None,
        "industries": [{"code": r.code, "title": r.title, "level": r.level, "parent": r.parent_code, "description": r.description, "examples": r.examples,
                        "establishments": est.get(r.code), "nuclear_specific": r.code == "221113"} for r in rows],
        "establishments_period": latest.period if latest else None, "establishments_provenance": obs.provenance(latest) if latest else None,
        "ecosystem": [{"slug": c.slug, "name": c.name, "summary": c.summary, "details": c.details, "crosswalk": cw.get(c.id, []), "route": f"/ecosystem/{c.slug}"} for c in cats],
        "note": "NAICS 221113 (Nuclear Electric Power Generation) is the only nuclear-specific code. Fuel cycle, medical, industrial, research and waste activities sit inside broader codes, so statistics for those codes are not nuclear statistics. Establishment counts shown are BLS QCEW private-ownership reporting units for 221113 only.",
        "sources": _sources(db, ["census-naics", "bls-qcew"]),
    }


@router.get("/industries/{code}", tags=["taxonomy"])
def industry(code: str, db: Db) -> dict:
    ind = db.scalar(select(m.Industry).where(m.Industry.code == code))
    if ind is None:
        raise HTTPException(404, "Not found")
    regions = obs.region_names(db)
    children = list(db.scalars(select(m.Industry).where(m.Industry.parent_code == code).order_by(m.Industry.code)))
    chain, cur = [], ind
    while cur.parent_code:
        cur = db.scalar(select(m.Industry).where(m.Industry.code == cur.parent_code))
        if cur is None:
            break
        chain.insert(0, {"code": cur.code, "title": cur.title})
    national = [o for o in obs.fetch(db, region="US") if o.entity_key.startswith(f"naics:{code}")]
    series: dict[str, list] = defaultdict(list)
    for o in national:
        series[f"{o.metric.slug}|{o.entity_key}|{o.dataset_version.dataset.slug}"].append(o)
    stats = []
    for rows in series.values():
        last = [r for r in rows if r.value is not None][-1:] or rows[-1:]
        stats.append({"metric": rows[0].metric.slug, "entity_key": rows[0].entity_key, "entity_label": rows[0].entity_label,
                      "dataset": rows[0].dataset_version.dataset.slug, "latest": obs.full(last[0], regions), "series": _series(rows)})
    segs = [{"slug": s.slug, "name": s.name, "route": CONTENT_TYPES["segments"].route_for(s)} for s in db.scalars(select(m.Segment).where(public_filter(m.Segment)))
            if any(str(n) == code or str(n).startswith(code) for n in (s.extra or {}).get("naics") or [])]
    cats = []
    for c in db.scalars(select(m.IndustryClassification).where(m.IndustryClassification.code == code)):
        cat = db.get(m.IndustryCategory, c.industry_category_id)
        if cat is not None and cat.status == "published":
            cats.append({"slug": cat.slug, "name": cat.name, "route": f"/ecosystem/{cat.slug}", "note": c.note})
    return {"code": ind.code, "title": ind.title, "level": ind.level, "classification_system": ind.classification_system, "description": ind.description,
            "examples": ind.examples, "ancestors": chain, "children": [{"code": c.code, "title": c.title, "description": c.description} for c in children],
            "statistics": stats, "segments": segs, "ecosystem": cats, "has_state_data": any(s["dataset"] == "bls-qcew-nuclear" for s in stats),
            "nuclear_specific": code == "221113", "sources": _sources(db, ind.source_refs or [])}


# ----------------------------------------------------------------------------- atlas (state-level only)
ATLAS_DEFAULT_ENTITY = {"net-generation": NUC, "nuclear-share-of-generation": NUC, "net-summer-capacity": NUC,
                        "employment": QCEW_PRIVATE, "establishments": QCEW_PRIVATE, "total-annual-wages": QCEW_PRIVATE, "average-annual-pay": QCEW_PRIVATE}


@router.get("/atlas/options", tags=["atlas"])
def atlas_options(db: Db) -> dict:
    dims = [d for d in obs.distinct_dimensions(db) if d["level"] == "state" and d["period_type"] in ("year", None)]
    metrics_ = {x.slug: x for x in db.scalars(select(m.Metric))}
    layers: dict[str, dict] = {}
    for d in dims:
        if d["metric"] not in ATLAS_DEFAULT_ENTITY:
            continue
        mt = metrics_[d["metric"]]
        layer = layers.setdefault(d["metric"], {"metric": mt.slug, "name": mt.name, "unit": mt.unit, "domain": mt.domain, "definition": mt.definition,
                                                "limitations": mt.limitations, "periods": set(), "entities": {}, "default_entity": ATLAS_DEFAULT_ENTITY[d["metric"]]})
        layer["periods"].add(d["period"])
        layer["entities"][d["entity_key"]] = d["entity_label"]
    out = []
    for layer in layers.values():
        layer["periods"] = sorted(layer["periods"])
        layer["entities"] = [{"key": k, "label": v} for k, v in sorted(layer["entities"].items())]
        out.append(layer)
    derived = [{"metric": "generation-change", "name": "Change in nuclear generation between two years", "unit": "percent", "domain": "production",
                "definition": "Percentage change in EIA nuclear net generation between the two selected years, computed by the Atlas.",
                "limitations": "Computed only where both years have nuclear generation. Plant retirements and uprates cause large swings in small fleets.",
                "derived": True, "default_entity": NUC}] if "net-generation" in layers and len(layers["net-generation"]["periods"]) > 1 else []
    return {"layers": sorted(out, key=lambda x: (x["domain"], x["name"])), "derived": derived,
            "geography": "States and the District of Columbia. The Atlas does not publish statistics below state level and shows no plant locations.",
            "planned_layers": ["Radioactive materials licensees by state (aggregate counts)", "Agreement State status", "State emergency planning programme indicators"]}


@router.get("/atlas/data", tags=["atlas"])
def atlas_data(db: Db, metric: str, period: str, entity: str | None = None, base_period: str | None = None) -> dict:
    regions = obs.region_names(db)
    entity = entity or ATLAS_DEFAULT_ENTITY.get(metric, NUC)
    if metric == "generation-change":
        if not base_period:
            raise HTTPException(422, "base_period is required for change metrics")
        new = {o.region_code: o for o in obs.fetch(db, metric="net-generation", entity_key=entity, period=period, dataset="eia-generation")}
        old = {o.region_code: o for o in obs.fetch(db, metric="net-generation", entity_key=entity, period=base_period, dataset="eia-generation")}
        if not new:
            raise HTTPException(404, "No data for this selection")
        rows, national, sample = [], None, next(iter(new.values()))
        for code in set(new) | set(old):
            o, b = new.get(code), old.get(code)
            v = obs.pct_change(o.value if o else None, b.value if b else None)
            fmt = lambda x: f"{x.value:,.0f} GWh" if x is not None and x.value is not None else "no nuclear generation reported"  # noqa: E731
            row = {"code": code, "abbrev": regions[code].abbrev, "name": regions[code].name, "value": None if v is None else round(v, 1),
                   "suppression_status": "none" if v is not None else "not_available", "quality_flag": None, "detail": f"{fmt(b)} → {fmt(o)}"}
            if code == "US":
                national = row
            elif regions[code].level == "state":
                rows.append(row)
        return {"metric": {"slug": metric, "name": f"Change in nuclear net generation, {base_period} to {period}", "unit": "percent",
                           "definition": "Computed by the Atlas from EIA net generation.", "limitations": "Only where both years have nuclear generation."},
                "period": f"{base_period}/{period}", "entity": {"key": entity, "label": sample.entity_label}, "rows": rows, "national": national,
                "provenance": obs.provenance(sample) | {"metric": None}, "derived": True, "diverging": True}
    data = obs.fetch(db, metric=metric, entity_key=entity, period=period)
    if not data:
        raise HTTPException(404, "No data for this selection")
    rows, national = [], None
    for o in data:
        r = regions[o.region_code]
        row = {"code": o.region_code, "abbrev": r.abbrev, "name": r.name, "value": o.value, "suppression_status": o.suppression_status,
               "quality_flag": o.quality_flag, "detail": o.note}
        if o.region_code == "US":
            national = row
        elif r.level == "state":
            rows.append(row)
    sample = data[0]
    p = obs.provenance(sample)
    return {"metric": p["metric"], "period": period, "entity": {"key": entity, "label": sample.entity_label}, "rows": rows, "national": national,
            "coverage": sample.coverage, "provenance": p, "derived": False, "diverging": False,
            "missing_note": "States without a row have no reported value for this measure (for nuclear generation and capacity: no operating nuclear plant in that year). They are shown as not available, never as zero."}


@router.get("/atlas/region/{code}", tags=["atlas"])
def atlas_region(code: str, db: Db) -> dict:
    regions = obs.region_names(db)
    r = regions.get(code)
    if r is None or r.level not in ("state", "nation") or code.startswith("C-"):
        raise HTTPException(404, "Unknown region")
    data = [o for o in obs.fetch(db, region=code) if o.period_type != "month"]
    by: dict[tuple[str, str], list] = defaultdict(list)
    for o in data:
        by[(o.metric.slug, o.entity_key)].append(o)
    headline, composition, history = [], [], []
    for (metric, entity), rows in by.items():
        valued = [x for x in rows if x.value is not None]
        last = valued[-1] if valued else rows[-1]
        if ATLAS_DEFAULT_ENTITY.get(metric) == entity:
            headline.append(obs.full(last, regions))
            history.append({"metric": metric, "name": last.metric.name, "unit": last.unit, "dataset": last.dataset_version.dataset.slug,
                            "series": _series(rows)})
        elif metric == "net-generation" and entity.startswith("energy_source:") and entity != ALL:
            composition.append({"entity_key": entity, "label": last.entity_label, "period": last.period, "value": last.value,
                                "suppression_status": last.suppression_status})
    return {"region": {"code": r.code, "abbrev": r.abbrev, "name": r.name, "level": r.level, "census_region": r.census_region},
            "headline": sorted(headline, key=lambda x: (x["metric"]["domain"], x["metric"]["name"])),
            "composition": sorted(composition, key=lambda x: -(x["value"] or 0)), "history": history,
            "note": "Blank cells are withheld or unavailable values, not zeros. A state with no nuclear rows had no nuclear generation reported by EIA."}


# ----------------------------------------------------------------------------- knowledge graph
GUIDED_PATHS = [
    {"slug": "from-ore-to-electricity", "title": "From uranium ore to electricity",
     "description": "Follow the front end of the fuel cycle to a reactor and the grid, and see the policy that shapes fuel supply.",
     "keys": ["fuelcycle:mining-and-milling", "fuelcycle:conversion", "fuelcycle:enrichment", "fuelcycle:fuel-fabrication", "reactor:pwr", "segment:civilian-nuclear-power", "regulation:russian-uranium-import-ban"]},
    {"slug": "isotopes-for-medicine", "title": "From reactor to patient",
     "description": "How a research-reactor isotope becomes a hospital scan, and why its supply chain is fragile.",
     "keys": ["isotope:mo-99", "isotope:tc-99m", "application:spect-imaging", "facility:nuclear-pharmacy", "guidance:isotope-supply-resilience", "sector:healthcare-and-public-health"]},
    {"slug": "defending-digital-assets", "title": "Defending critical digital assets",
     "description": "Follow one threat category to the controls that address it and the regulation and guidance behind them.",
     "keys": ["threat:ransomware", "control:defensive-architecture-levels", "control:one-way-data-transfer", "control:offline-backups", "regulation:10-cfr-73-54", "regulation:nrc-rg-5-71", "technology:digital-instrumentation-control"]},
    {"slug": "learning-from-incidents", "title": "Learning from incidents",
     "description": "From official investigations of historical events to the safety principles and rules they reinforced.",
     "keys": ["incident:three-mile-island-1979", "incident:fukushima-daiichi-2011", "safety:defense-in-depth", "safety:severe-accident-management", "safety:safety-culture", "org:nrc"]},
    {"slug": "waste-stewardship", "title": "The long road for spent fuel",
     "description": "From the reactor pool to dry storage and the unresolved question of disposal.",
     "keys": ["waste:spent-nuclear-fuel", "fuelcycle:wet-storage", "fuelcycle:dry-storage", "fuelcycle:geologic-disposal", "regulation:nwpa", "guidance:consent-based-siting"]},
]


def _graph_payload(db, nodes: list[m.KnowledgeGraphNode], edges: list[m.KnowledgeGraphEdge]) -> dict:
    keys = {n.key for n in nodes}
    return {
        "nodes": [{"key": n.key, "type": n.type, "label": n.label, "route": n.route, "classification": n.classification} for n in nodes],
        "edges": [{"id": e.id, "source": e.source_key, "target": e.target_key, "rel": e.rel_type, "confidence": e.confidence,
                   "verification_status": e.verification_status} for e in edges if e.source_key in keys and e.target_key in keys],
    }


@router.get("/graph", tags=["knowledge graph"])
def graph(db: Db, types: str | None = None, rels: str | None = None, q: str | None = None, center: str | None = None,
          depth: int = Query(1, ge=1, le=2), path: str | None = None, limit: int = Query(350, ge=10, le=1500)) -> dict:
    all_nodes = list(db.scalars(select(m.KnowledgeGraphNode).where(public_filter(m.KnowledgeGraphNode))))
    all_edges = list(db.scalars(select(m.KnowledgeGraphEdge).where(public_filter(m.KnowledgeGraphEdge))))
    meta = {"types": dict(Counter(n.type for n in all_nodes)), "rels": dict(Counter(e.rel_type for e in all_edges)),
            "total_nodes": len(all_nodes), "total_edges": len(all_edges),
            "guided_paths": [{k: p[k] for k in ("slug", "title", "description")} for p in GUIDED_PATHS]}
    by_key = {n.key: n for n in all_nodes}
    type_set = set(types.split(",")) if types else None
    rel_set = set(rels.split(",")) if rels else None
    edges = [e for e in all_edges if not rel_set or e.rel_type in rel_set]
    adj: dict[str, list[m.KnowledgeGraphEdge]] = defaultdict(list)
    for e in edges:
        adj[e.source_key].append(e); adj[e.target_key].append(e)

    highlight: list[str] = []
    if path:
        gp = next((p for p in GUIDED_PATHS if p["slug"] == path), None)
        if gp is None:
            raise HTTPException(404, "Unknown guided path")
        highlight = [k for k in gp["keys"] if k in by_key]
        keep = set(highlight)
        for k in highlight:
            for e in adj[k]:
                other = e.target_key if e.source_key == k else e.source_key
                if by_key[other].type not in ("Source", "Dataset"):
                    keep.add(other)
                if len(keep) > 90:
                    break
    elif center:
        if center not in by_key:
            raise HTTPException(404, "Unknown node")
        keep, frontier = {center}, {center}
        for _ in range(depth):
            nxt = set()
            for k in frontier:
                for e in adj[k]:
                    other = e.target_key if e.source_key == k else e.source_key
                    if not type_set or by_key[other].type in type_set:
                        nxt.add(other)
            frontier = nxt - keep
            keep |= nxt
    else:
        cand = [n for n in all_nodes if (not type_set or n.type in type_set)]
        if not type_set:
            cand = [n for n in cand if n.type not in ("Source", "Dataset")]  # provenance nodes are opt-in to keep the default view legible
        if q:
            ql = q.lower()
            cand = [n for n in cand if ql in n.label.lower() or ql in n.key]
        keep = {n.key for n in cand}
    nodes = [by_key[k] for k in keep]
    truncated = len(nodes) > limit
    if truncated:
        deg = Counter()
        for e in edges:
            if e.source_key in keep and e.target_key in keep:
                deg[e.source_key] += 1; deg[e.target_key] += 1
        must = set(highlight) | ({center} if center else set())
        nodes = sorted(nodes, key=lambda n: (n.key not in must, -deg[n.key]))[:limit]
    return _graph_payload(db, nodes, edges) | {"meta": meta, "truncated": truncated, "highlight": highlight,
                                              "path": next((p for p in GUIDED_PATHS if p["slug"] == path), None) if path else None}


@router.get("/graph/node", tags=["knowledge graph"])
def graph_node(key: str, db: Db) -> dict:
    n = db.scalar(select(m.KnowledgeGraphNode).where(m.KnowledgeGraphNode.key == key, public_filter(m.KnowledgeGraphNode)))
    if n is None:
        raise HTTPException(404, "Unknown node")
    edges = list(db.scalars(select(m.KnowledgeGraphEdge).where(or_(m.KnowledgeGraphEdge.source_key == key, m.KnowledgeGraphEdge.target_key == key),
                                                               public_filter(m.KnowledgeGraphEdge))))
    others = _node_lookup(db, [e.target_key if e.source_key == key else e.source_key for e in edges])
    rels = []
    for e in edges:
        other = others.get(e.target_key if e.source_key == key else e.source_key)
        if other is None:
            continue
        rels.append({"id": e.id, "rel": e.rel_type, "direction": "out" if e.source_key == key else "in",
                     "other": {"key": other.key, "label": other.label, "type": other.type, "route": other.route},
                     "source_identifier": e.source_slug, "citation_url": e.citation_url, "evidence": e.evidence, "confidence": e.confidence,
                     "valid_from": e.valid_from, "valid_to": e.valid_to, "publication_date": e.publication_date,
                     "review_date": e.review_date.isoformat() if e.review_date else None, "verification_status": e.verification_status,
                     "disclosure_classification": e.classification})
    return {"key": n.key, "type": n.type, "label": n.label, "summary": n.summary, "route": n.route, "classification": n.classification, "relationships": rels}


@router.get("/graph/export", tags=["knowledge graph"])
def graph_export(db: Db, types: str | None = None, rels: str | None = None) -> Response:
    """Export of the approved public graph (published nodes and edges only) with edge provenance."""
    import json
    type_set = set(types.split(",")) if types else None
    rel_set = set(rels.split(",")) if rels else None
    nodes = [n for n in db.scalars(select(m.KnowledgeGraphNode).where(public_filter(m.KnowledgeGraphNode))) if not type_set or n.type in type_set]
    keys = {n.key for n in nodes}
    edges = [e for e in db.scalars(select(m.KnowledgeGraphEdge).where(public_filter(m.KnowledgeGraphEdge)))
             if e.source_key in keys and e.target_key in keys and (not rel_set or e.rel_type in rel_set)]
    payload = {"title": "Nuclear Reactors, Materials and Waste Intelligence Atlas - public knowledge graph", "publisher": "Applied Insight",
               "notice": "Sector-, industry- and concept-level entities only. Contains no facility-level, unit-level, security or material-location data.",
               "nodes": [{"key": n.key, "type": n.type, "label": n.label, "summary": n.summary} for n in nodes],
               "edges": [{"source": e.source_key, "target": e.target_key, "type": e.rel_type, "source_identifier": e.source_slug, "citation_url": e.citation_url,
                          "evidence": e.evidence, "confidence": e.confidence, "verification_status": e.verification_status,
                          "review_date": e.review_date.isoformat() if e.review_date else None} for e in edges]}
    return Response(json.dumps(scrub(payload), indent=1), media_type="application/json",
                    headers={"Content-Disposition": 'attachment; filename="atlas-knowledge-graph.json"'})


# ----------------------------------------------------------------------------- relationships
@router.get("/cross-sector", tags=["relationships"])
def cross_sector(db: Db) -> dict:
    sectors = list(db.scalars(select(m.Sector).order_by(m.Sector.number)))
    primary = next((s for s in sectors if s.is_primary), None)
    primary_key = f"sector:{primary.slug}" if primary else ""
    rels = list(db.scalars(select(m.IndustryRelationship).where(m.IndustryRelationship.kind == "cross_sector", public_filter(m.IndustryRelationship)).order_by(m.IndustryRelationship.id)))
    by: dict[str, dict] = {}
    for r in rels:
        slug = r.details.get("sector")
        e = by.setdefault(slug, {"flows": [], "profile": {}, "confidence": r.confidence, "evidence_status": r.evidence_status, "sources": _sources(db, r.source_refs or [])})
        e["flows"].append({"from": r.from_key.split(":")[1], "to": r.to_key.split(":")[1], "from_label": r.from_label, "to_label": r.to_label,
                           "type": r.rel_type, "exchanged": r.exchanged, "description": r.description,
                           "direction": "to_primary" if r.to_key == primary_key else "from_primary"})
        if r.details.get("profile"):
            prof = dict(r.details["profile"])
            prof["public_research"] = _sources(db, prof.get("public_research") or [])
            e["profile"] = prof
    return {"sectors": [{"slug": s.slug, "name": s.name, "number": s.number, "srma": s.srma, "is_primary": s.is_primary, **by.get(s.slug, {"flows": []})} for s in sectors],
            "note": "Sector-level relationships only. The Atlas does not describe dependency chains of specific facilities.",
            "primary": primary.slug if primary else None, "sources": _sources(db, ["cisa-sectors", "cisa-nuclear-sector"])}


@router.get("/supply-chain", tags=["relationships"])
def supply_chain(db: Db) -> dict:
    rows = list(db.scalars(select(m.IndustryRelationship).where(m.IndustryRelationship.kind.in_(("supply_chain", "supply_chain_node")), public_filter(m.IndustryRelationship)).order_by(m.IndustryRelationship.id)))
    nodes = [{"key": r.from_key, "label": r.from_label, "layer": r.details.get("layer"), "description": r.description} for r in rows if r.kind == "supply_chain_node"]
    links = [{"from": r.from_key, "to": r.to_key, "from_label": r.from_label, "to_label": r.to_label, "exchanged": r.exchanged, "description": r.description,
              "confidence": r.confidence, "evidence_status": r.evidence_status, "sources": _sources(db, r.source_refs or [])} for r in rows if r.kind == "supply_chain"]
    strategies = [{"slug": g.slug, "name": g.name, "summary": g.summary, "details": g.details}
                  for g in db.scalars(select(m.GuidanceTopic).where(m.GuidanceTopic.category == "Supply chain strategy", public_filter(m.GuidanceTopic)))]
    return {"nodes": nodes, "links": links, "strategies": strategies,
            "note": "Industry-level categories only. Link widths in diagrams are uniform: no quantities are implied. Confidence and evidence status are shown for each link.",
            "quantitative_status": "Material flows, uranium purchases by origin and isotope volumes are not ingested; no quantities are implied."}


# ----------------------------------------------------------------------------- search, data registry, research, route resolution
@router.get("/search", tags=["search"])
def search(db: Db, q: str = Query(..., min_length=1, max_length=120), limit: int = Query(20, ge=1, le=50), types: str | None = None) -> dict:
    hits = get_index(db).search(q, limit=limit, types=set(types.split(",")) if types else None)
    return {"query": q, "count": len(hits), "results": [{"key": d.key, "type": d.type, "type_label": d.type_label, "title": d.title,
                                                         "summary": d.summary[:260], "route": d.route, "score": round(s, 4)} for d, s in hits]}


@router.get("/data/registry", tags=["data"])
def registry(db: Db) -> dict:
    datasets = []
    for ds in db.scalars(select(m.Dataset).order_by(m.Dataset.name)):
        versions = [{"id": v.id, "label": v.version_label, "retrieved_at": v.retrieved_at.isoformat(), "last_verified": v.verified_at.isoformat() if v.verified_at else None,
                     "row_count": v.row_count, "source_urls": (v.source_url or "").split("\n") if v.source_url else [], "snapshot_path": v.snapshot_path,
                     "quality": {k: v.quality_report.get(k) for k in ("rows_read", "rows_valid", "rows_rejected", "rejections", "missing_values", "notes") if k in (v.quality_report or {})}}
                    for v in ds.versions if v.status == "published" and v.classification != "rejected"]
        datasets.append({"slug": ds.slug, "name": ds.name, "description": ds.description, "methodology": ds.methodology, "limitations": ds.limitations,
                         "coverage": ds.coverage, "update_frequency": ds.update_frequency, "source": ds.source.slug, "versions": versions, "loaded": bool(versions)})
    used = Counter()
    for ct in CONTENT_TYPES.values():
        for refs in db.scalars(select(ct.model.source_refs).where(public_filter(ct.model))):
            used.update(refs or [])
    sources = [{"slug": s.slug, "name": s.name, "publisher": s.publisher, "url": s.url or None, "license": s.license, "access_method": s.access_method,
                "notes": s.notes, "content_records_citing": used.get(s.slug, 0), "datasets": [d["slug"] for d in datasets if d["source"] == s.slug]}
               for s in db.scalars(select(m.Source).order_by(m.Source.publisher, m.Source.name))]
    jobs = [{"id": j.id, "adapter": j.adapter, "dataset": j.dataset_slug, "status": j.status, "started_at": j.started_at.isoformat(),
             "rows_read": j.rows_read, "rows_loaded": j.rows_loaded, "rows_rejected": j.rows_rejected}
            for j in db.scalars(select(m.IngestionJob).order_by(m.IngestionJob.id.desc()).limit(25))]
    return {"sources": sources, "datasets": datasets, "ingestion_jobs": jobs,
            "pipeline": ["Source discovery", "Ingestion", "Validation", "Normalization", "Aggregation", "Disclosure review", "Entity resolution", "Storage", "Review", "Publication"],
            "classifications": ["public_educational", "public_statistical", "synthetic", "private_organizational", "restricted", "rejected"],
            "workflow": ["draft", "validated", "reviewed", "approved", "published", "archived"],
            "disclosure": {"min_cell_size": get_settings().min_cell_size, "finest_geography": "state"}}


@router.get("/research", tags=["research"])
def research(db: Db, q: str | None = None, theme: str | None = None, year_from: int | None = None, open_access: bool | None = None,
             limit: int = Query(60, ge=1, le=200)) -> dict:
    query = select(m.ResearchPublication).where(public_filter(m.ResearchPublication))
    if theme:
        query = query.where(m.ResearchPublication.theme == theme)
    if year_from:
        query = query.where(m.ResearchPublication.year >= year_from)
    if open_access is not None:
        query = query.where(m.ResearchPublication.is_open_access.is_(open_access))
    if q:
        like = f"%{q.lower()}%"
        query = query.where(or_(func.lower(m.ResearchPublication.title).like(like), m.ResearchPublication.openalex_id == q))
    rows = list(db.scalars(query.order_by(m.ResearchPublication.cited_by_count.desc()).limit(limit)))
    themes = Counter(db.scalars(select(m.ResearchPublication.theme).where(public_filter(m.ResearchPublication))))
    retrieved = db.scalar(select(func.max(m.ResearchPublication.retrieved_at)))
    return {"count": len(rows), "themes": [{"name": k, "count": v} for k, v in themes.items() if k], "retrieved_at": retrieved.isoformat() if retrieved else None,
            "items": [{"id": p.openalex_id, "title": p.title, "year": p.year, "venue": p.venue, "authors": p.authors, "cited_by_count": p.cited_by_count,
                       "topics": p.topics, "is_open_access": p.is_open_access, "url": p.url, "doi": p.doi, "theme": p.theme,
                       "openalex_url": f"https://openalex.org/{p.openalex_id}"} for p in rows],
            "sources": _sources(db, ["openalex"]),
            "note": "Bibliographic metadata from OpenAlex, selected by fixed search queries and ranked by citations. Inclusion is automated and is not an endorsement."}


@router.get("/resolve", tags=["search"])
def resolve(db: Db, paths: str = Query(..., max_length=4000)) -> dict:
    """Resolve application paths to public titles and summaries (used by collections and briefs)."""
    wanted = [p.strip() for p in paths.split(",") if p.strip()][:40]
    nodes = {n.route: n for n in db.scalars(select(m.KnowledgeGraphNode).where(m.KnowledgeGraphNode.route.in_(wanted), public_filter(m.KnowledgeGraphNode)))}
    out = []
    for p in wanted:
        n = nodes.get(p)
        item: dict[str, Any] = {"path": p, "found": n is not None}
        if n is not None:
            item.update(title=n.label, type=n.type, summary=n.summary)
            prefix, _, slug = n.key.partition(":")
            ct = PREFIX_TO_TYPE.get(prefix)
            if ct is not None:
                rec = db.scalar(select(ct.model).where(ct.model.slug == slug, public_filter(ct.model)))
                if rec is not None:
                    item["sources"] = _sources(db, rec.source_refs or [])
        out.append(item)
    return {"items": out}


_ = parse_related  # re-exported for tests
