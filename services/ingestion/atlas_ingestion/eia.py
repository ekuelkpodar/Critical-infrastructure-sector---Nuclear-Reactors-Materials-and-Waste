"""U.S. Energy Information Administration Open Data API v2.

Three datasets, all at state level or coarser:

* ``eia-generation`` - annual net generation by state for nuclear and all sources (plus the national mix by
  energy source and monthly national nuclear generation). The nuclear share of a state's generation is
  computed by this adapter from the two published values and labelled as computed.
* ``eia-nuclear-capacity`` - annual net summer capacity of nuclear generators by state.
* ``eia-nuclear-outages`` - EIA's *fleet-wide* daily nuclear capacity and capacity out of service, averaged by
  this adapter to calendar months. EIA also publishes outages per generating unit; the Atlas deliberately
  does not request or store unit-level data.

The API needs a key. EIA's public ``DEMO_KEY`` works for these small requests; set ``ATLAS_EIA_API_KEY``
(free registration) for regular use.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, RateLimiter, Snapshot, http_client, request_with_retry
from .regions import ABBREV_TO_FIPS

API = "https://api.eia.gov/v2"
GEN_ROUTE = "/electricity/electric-power-operational-data/data/"
CAP_ROUTE = "/electricity/state-electricity-profiles/capability/data/"
OUT_ROUTE = "/nuclear-outages/us-nuclear-outages/data/"

# EIA fuel type id -> (entity key, label). Only these are requested for the national mix.
FUELS = {
    "NUC": ("energy_source:nuclear", "Nuclear"),
    "COW": ("energy_source:coal", "Coal (all coal products)"),
    "NG": ("energy_source:natural-gas", "Natural gas"),
    "HYC": ("energy_source:hydro", "Conventional hydroelectric"),
    "WND": ("energy_source:wind", "Wind"),
    "SUN": ("energy_source:solar", "Solar (utility-scale)"),
    "PET": ("energy_source:petroleum", "Petroleum"),
    "ALL": ("energy_source:all", "All energy sources"),
}
GEN_COVERAGE = "EIA electric power operational data, all sectors (sectorid 99), net generation; converted from thousand MWh to GWh (1:1)."


def _key() -> str:
    return get_settings().eia_api_key or "DEMO_KEY"


def _region(location: str) -> str | None:
    if location == "US":
        return "US"
    return ABBREV_TO_FIPS.get(location)


def _num(v) -> float | None:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def parse_generation(rows: list[dict], *, monthly: bool = False) -> list[ObservationRecord]:
    """EIA net generation rows -> observations (GWh). Rows for locations finer or other than state/US are dropped."""
    out: list[ObservationRecord] = []
    for r in rows:
        region = _region(r.get("location", ""))
        fuel = FUELS.get(r.get("fueltypeid", ""))
        if region is None or fuel is None or str(r.get("sectorid")) != "99":
            continue
        v = _num(r.get("generation"))
        out.append(ObservationRecord(
            metric="net-generation", entity_type="energy_source", entity_key=fuel[0], entity_label=fuel[1], region_code=region,
            period=r["period"], period_type="month" if monthly else "year", unit="GWh", value=v,
            suppression_status="none" if v is not None else "not_available", coverage=GEN_COVERAGE,
            note=None if v is not None else "No value published by EIA for this selection."))
    return out


def derive_nuclear_share(records: list[ObservationRecord]) -> list[ObservationRecord]:
    """Nuclear share of total net generation, computed from two published EIA values for the same state and year."""
    by = {(r.entity_key, r.region_code, r.period): r for r in records if r.period_type == "year"}
    out: list[ObservationRecord] = []
    for (ent, region, period), nuc in by.items():
        if ent != "energy_source:nuclear":
            continue
        tot = by.get(("energy_source:all", region, period))
        if tot is None:
            continue
        ok = nuc.value is not None and tot.value not in (None, 0)
        out.append(ObservationRecord(
            metric="nuclear-share-of-generation", entity_type="energy_source", entity_key="energy_source:nuclear", entity_label="Nuclear",
            region_code=region, period=period, unit="percent", value=round(100 * nuc.value / tot.value, 2) if ok else None,
            suppression_status="none" if ok else "not_available",
            coverage="Computed by the Atlas: EIA nuclear net generation divided by EIA net generation from all sources, same state and year.",
            note=None if ok else "One of the two EIA values is unavailable."))
    return out


def parse_capacity(rows: list[dict]) -> list[ObservationRecord]:
    out: list[ObservationRecord] = []
    for r in rows:
        region = _region(r.get("stateId", ""))
        if region is None or r.get("energysourceid") != "NUC" or r.get("producertypeid") != "TOT":
            continue
        v = _num(r.get("capability"))
        out.append(ObservationRecord(
            metric="net-summer-capacity", entity_type="energy_source", entity_key="energy_source:nuclear", entity_label="Nuclear",
            region_code=region, period=r["period"], unit="MW", value=v, suppression_status="none" if v is not None else "not_available",
            coverage="EIA State Electricity Profiles, net summer capacity, all producer types (TOT), nuclear."))
    return out


def aggregate_outages(rows: list[dict]) -> list[ObservationRecord]:
    """Daily fleet-wide values -> calendar-month means. Months with fewer than 20 reported days are not published."""
    days: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    for r in rows:
        cap, out_, pct = _num(r.get("capacity")), _num(r.get("outage")), _num(r.get("percentOutage"))
        if None in (cap, out_, pct):
            continue
        days[r["period"][:7]].append((cap, out_, pct))
    recs: list[ObservationRecord] = []
    for month, vals in sorted(days.items()):
        n = len(vals)
        complete = n >= 20
        cov = f"Mean of {n} daily fleet-wide values reported by EIA for the month (computed by the Atlas)."
        for metric, idx, unit in (("fleet-capacity", 0, "MW"), ("fleet-outage-capacity", 1, "MW"), ("fleet-outage-percent", 2, "percent")):
            v = round(sum(x[idx] for x in vals) / n, 2) if complete else None
            recs.append(ObservationRecord(
                metric=metric, entity_type="fleet", entity_key="fleet:us-nuclear", entity_label="U.S. nuclear fleet", region_code="US",
                period=month, period_type="month", unit=unit, value=v, suppression_status="none" if complete else "not_available",
                quality_flag=None if complete else "incomplete month", coverage=cov,
                note=None if complete else "Fewer than 20 daily values; the monthly mean is not published."))
    return recs


def _get_all(client, limiter: RateLimiter, route: str, params: list[tuple[str, str]], urls: list[str]) -> list[dict]:
    rows: list[dict] = []
    offset = 0
    while True:
        limiter.wait()
        p = [*params, ("api_key", _key()), ("offset", str(offset)), ("length", "5000")]
        r = request_with_retry(client, "GET", API + route, params=p)
        urls.append(str(r.request.url).replace(_key(), "<key>"))
        resp = r.json()["response"]
        batch = resp.get("data") or []
        rows.extend(batch)
        offset += len(batch)
        if not batch or offset >= int(resp.get("total") or 0):
            return rows


def fetch_generation(start: int = 2001) -> Snapshot:
    today = date.today()
    snap = Snapshot(dataset="eia-generation", adapter="eia", version_label=today.isoformat(), retrieved_at=today)
    lim = RateLimiter(1)
    with http_client(90, library_user_agent=True) as c:
        base = [("frequency", "annual"), ("data[0]", "generation"), ("facets[sectorid][]", "99"), ("start", str(start))]
        states = _get_all(c, lim, GEN_ROUTE, [*base, ("facets[fueltypeid][]", "NUC"), ("facets[fueltypeid][]", "ALL")], snap.source_urls)
        mix = _get_all(c, lim, GEN_ROUTE, [*base, ("facets[location][]", "US"), *[("facets[fueltypeid][]", f) for f in FUELS if f not in ("NUC", "ALL")]],
                       snap.source_urls)
        monthly = _get_all(c, lim, GEN_ROUTE, [("frequency", "monthly"), ("data[0]", "generation"), ("facets[sectorid][]", "99"),
                                               ("facets[location][]", "US"), ("facets[fueltypeid][]", "NUC"), ("start", "2015-01")], snap.source_urls)
    annual = parse_generation(states) + parse_generation(mix)
    snap.records = annual + derive_nuclear_share(annual) + parse_generation(monthly, monthly=True)
    snap.notes = ["Net generation converted from thousand MWh to GWh (identical magnitude).",
                  "Nuclear share is computed by the Atlas from two published EIA values; it is not an EIA-published figure.",
                  "The most recent year may be preliminary in EIA's data and can be revised."]
    return snap


def fetch_capacity(start: int = 2001) -> Snapshot:
    today = date.today()
    snap = Snapshot(dataset="eia-nuclear-capacity", adapter="eia", version_label=today.isoformat(), retrieved_at=today)
    with http_client(90, library_user_agent=True) as c:
        rows = _get_all(c, RateLimiter(1), CAP_ROUTE, [("frequency", "annual"), ("data[0]", "capability"), ("facets[energysourceid][]", "NUC"),
                                                         ("facets[producertypeid][]", "TOT"), ("start", str(start))], snap.source_urls)
    snap.records = parse_capacity(rows)
    snap.notes = ["Net summer capacity is the maximum output generators can supply in summer peak conditions; it differs from nameplate capacity."]
    return snap


def fetch_outages() -> Snapshot:
    today = date.today()
    snap = Snapshot(dataset="eia-nuclear-outages", adapter="eia", version_label=today.isoformat(), retrieved_at=today)
    with http_client(90, library_user_agent=True) as c:
        rows = _get_all(c, RateLimiter(1), OUT_ROUTE, [("frequency", "daily"), ("data[0]", "capacity"), ("data[1]", "outage"), ("data[2]", "percentOutage"),
                                                         ("sort[0][column]", "period"), ("sort[0][direction]", "asc")], snap.source_urls)
    snap.records = aggregate_outages(rows)
    snap.notes = [f"{len(rows)} daily fleet-wide rows aggregated to monthly means; no unit-level outage data was requested or stored."]
    return snap


def fetch() -> list[Snapshot]:
    return [fetch_generation(), fetch_capacity(), fetch_outages()]
