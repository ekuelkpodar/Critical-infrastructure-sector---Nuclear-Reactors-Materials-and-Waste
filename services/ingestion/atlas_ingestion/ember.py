"""Ember yearly electricity data (CC BY 4.0): national nuclear generation, share and capacity for comparison.

Only national totals and a few world aggregates are kept. Countries are stored as nation-level regions
(``C-<ISO3>``; the United States keeps ``US``). Values are stored exactly as published by Ember.
"""
from __future__ import annotations

import csv
import io
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import COUNTRIES, WORLD_AGGREGATES, aggregate_code, country_code

URL = "https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv"
METRICS = (  # column -> (metric, unit)
    ("Generation (TWh)", "international-nuclear-generation", "TWh"),
    ("Share of generation (%)", "international-nuclear-share", "percent"),
    ("Capacity (GW)", "international-nuclear-capacity", "GW"),
)
COVERAGE = "Ember Yearly Electricity Data, source 'Nuclear', national totals as published (CC BY 4.0)."


def parse_ember(text: str, start_year: int = 2000) -> list[ObservationRecord]:
    out: list[ObservationRecord] = []
    for r in csv.DictReader(io.StringIO(text)):
        if r.get("Electricity source") != "Nuclear" or not r.get("Year", "").isdigit() or int(r["Year"]) < start_year:
            continue
        iso, area, kind = r.get("ISO 3 code") or "", r.get("Area") or "", r.get("Area type") or ""
        if kind.startswith("Country") and (iso in COUNTRIES or iso == "USA"):
            region = country_code(iso)
        elif kind == "Region" and area in WORLD_AGGREGATES:
            region = aggregate_code(area)
        else:
            continue
        for col, metric, unit in METRICS:
            raw = (r.get(col) or "").strip()
            v = float(raw) if raw else None
            out.append(ObservationRecord(
                metric=metric, entity_type="energy_source", entity_key="energy_source:nuclear", entity_label="Nuclear", region_code=region,
                period=r["Year"], unit=unit, value=v, suppression_status="none" if v is not None else "not_available", coverage=COVERAGE,
                note=None if v is not None else "Not published by Ember for this year."))
    return out


def fetch() -> Snapshot:
    today = date.today()
    snap = Snapshot(dataset="ember-global-nuclear", adapter="ember", version_label=today.isoformat(), retrieved_at=today, source_urls=[URL])
    dest = get_settings().raw_dir / "ember" / f"release_generation_yearly_global-{today.isoformat()}.csv"
    with http_client(180) as c:
        download(c, URL, dest)
    snap.raw_checksums = {dest.name: sha256_file(dest)}
    snap.records = parse_ember(dest.read_text(encoding="utf-8"))
    snap.notes = ["Ember compiles national statistics (including EIA for the United States); figures can differ slightly from EIA's own series.",
                  "Ember data is licensed CC BY 4.0: attribute 'Ember' when reusing."]
    return snap
