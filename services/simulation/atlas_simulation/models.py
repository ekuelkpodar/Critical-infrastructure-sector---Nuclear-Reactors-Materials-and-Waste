"""Synthetic, educational models for the Nuclear Reactors, Materials and Waste atlas.

Every model runs on fictional, abstract quantities: a fictional fleet, fictional isotope producers, a
fictional licensing office, a fictional storage system and a fictional emergency drill. Nothing references a
real plant, company, location, network, inventory or security arrangement, and no model searches for things
to disrupt: disruptions are exogenous random events, and the only levers offered to the user are defensive or
administrative (maintenance, spares, redundancy, reserve capacity, staffing, training, planning).
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
import simpy
from pydantic import BaseModel, Field


def _band(a: np.ndarray) -> dict[str, list[float]]:
    """Percentile band across runs (axis 0) for each time step."""
    p5, p50, p95 = np.percentile(a, [5, 50, 95], axis=0)
    return {"p5": np.round(p5, 2).tolist(), "p50": np.round(p50, 2).tolist(), "p95": np.round(p95, 2).tolist(),
            "mean": np.round(a.mean(axis=0), 2).tolist()}


def _stat(a: np.ndarray, digits: int = 3) -> dict[str, float]:
    return {"mean": round(float(a.mean()), digits), "p5": round(float(np.percentile(a, 5)), digits),
            "p95": round(float(np.percentile(a, 95)), digits)}


# --------------------------------------------------------------------------- 1. Fleet availability (Monte Carlo)
class FleetAvailabilityParams(BaseModel):
    units: int = Field(12, ge=2, le=40, title="Fictional generating units")
    horizon_days: int = Field(730, ge=180, le=1460, title="Horizon (days)")
    runs: int = Field(300, ge=50, le=2000, title="Monte Carlo runs")
    cycle_months: float = Field(18, ge=12, le=24, title="Operating cycle between refuelling outages (months)")
    refuelling_days: float = Field(35, ge=15, le=90, title="Planned refuelling outage length (days)")
    forced_outages_per_unit_year: float = Field(1.0, ge=0, le=6, title="Unplanned outage events per unit-year")
    repair_days_mean: float = Field(12, ge=1, le=60, title="Average unplanned outage length (days)")
    maintenance_effectiveness: float = Field(0.0, ge=0, le=1, title="Preventive maintenance effectiveness (0-1)")
    spare_parts_readiness: float = Field(0.0, ge=0, le=1, title="Critical spare parts readiness (0-1)")
    outage_planning: float = Field(0.0, ge=0, le=1, title="Refuelling outage planning maturity (0-1)")


def fleet_availability(p: FleetAvailabilityParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n, T, U = p.runs, p.horizon_days, p.units
    cycle = p.cycle_months * 30.4
    refuel = p.refuelling_days * (1 - 0.35 * p.outage_planning)
    rate = p.forced_outages_per_unit_year * (1 - 0.6 * p.maintenance_effectiveness) / 365.0
    repair_mean = p.repair_days_mean * (1 - 0.5 * p.spare_parts_readiness)
    sigma = 0.6
    mu = math.log(max(repair_mean, 0.5)) - sigma**2 / 2
    avail = np.empty((n, T))
    forced_lost = np.zeros(n)
    planned_lost = np.zeros(n)
    phase = rng.uniform(0, cycle, size=(n, U))  # staggered refuelling schedules
    down_until = np.zeros((n, U))
    for t in range(T):
        pos = (t + phase) % cycle
        planned = pos < refuel
        new = (rng.random((n, U)) < rate) & (down_until <= t) & ~planned
        if new.any():
            down_until[new] = t + np.maximum(1, rng.lognormal(mu, sigma, size=int(new.sum())))
        forced = (down_until > t) & ~planned
        online = ~(planned | forced)
        avail[:, t] = online.mean(axis=1) * 100
        forced_lost += forced.sum(axis=1)
        planned_lost += planned.sum(axis=1)
    cf = avail.mean(axis=1)
    weeks = T // 7
    weekly = avail[:, : weeks * 7].reshape(n, weeks, 7).mean(axis=2)
    total = U * T
    return {
        "time": list(range(weeks)),
        "time_label": "Week",
        "series": {"available_capacity_pct": _band(weekly)},
        "summary": {
            "fleet_availability_pct": _stat(cf, 2),
            "lowest_weekly_availability_pct": _stat(weekly.min(axis=1), 1),
            "share_of_unit_days_lost_to_unplanned_outages_pct": _stat(forced_lost / total * 100, 2),
            "share_of_unit_days_in_planned_outages_pct": _stat(planned_lost / total * 100, 2),
        },
        "headline": {"label": "Average fleet availability", "value": round(float(cf.mean()), 1), "unit": "%"},
        "units": "share of fictional units online (%)",
    }


# --------------------------------------------------------------------------- 2. Isotope supply disruption (Monte Carlo)
class IsotopeSupplyParams(BaseModel):
    horizon_weeks: int = Field(52, ge=12, le=156, title="Horizon (weeks)")
    runs: int = Field(400, ge=50, le=2000, title="Monte Carlo runs")
    producers: int = Field(4, ge=1, le=8, title="Fictional producers (redundancy)")
    unplanned_outage_prob: float = Field(0.02, ge=0, le=0.2, title="Weekly chance a producer has an unplanned outage")
    outage_weeks_mean: float = Field(6, ge=1, le=52, title="Average unplanned outage length (weeks)")
    maintenance_weeks_per_year: float = Field(4, ge=0, le=12, title="Planned maintenance weeks per producer per year")
    reserve_capacity: float = Field(0.1, ge=0, le=1, title="Outage reserve capacity (share of demand)")
    coordinated_scheduling: float = Field(0.0, ge=0, le=1, title="Coordinated maintenance scheduling (0-1)")
    demand_conservation: float = Field(0.0, ge=0, le=0.4, title="Demand that can be deferred or substituted in a shortage (share)")


def isotope_supply_disruption(p: IsotopeSupplyParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n, W, K = p.runs, p.horizon_weeks, p.producers
    demand = 100.0
    share = demand / K
    cap = share * (1 + p.reserve_capacity)  # each producer can surge to cover reserve
    maint = p.maintenance_weeks_per_year / 52.0
    # Without coordination, maintenance windows land at random and can overlap; coordination spreads them out.
    period = 52
    if p.coordinated_scheduling > 0:
        even = (np.arange(K) * period / K)[None, :]
        rand = rng.uniform(0, period, size=(n, K))
        offset = p.coordinated_scheduling * even + (1 - p.coordinated_scheduling) * rand
    else:
        offset = rng.uniform(0, period, size=(n, K))
    maint_len = maint * period
    down_until = np.zeros((n, K))
    supply_hist = np.empty((n, W))
    met_hist = np.empty((n, W))
    for w in range(W):
        in_maint = ((w + offset) % period) < maint_len
        new = (rng.random((n, K)) < p.unplanned_outage_prob) & (down_until <= w)
        if new.any():
            down_until[new] = w + np.maximum(1, rng.exponential(p.outage_weeks_mean, size=int(new.sum())))
        up = ~(in_maint | (down_until > w))
        supply = np.minimum(up.sum(axis=1) * cap, demand)
        # Short-lived product cannot be stockpiled: each week stands alone.
        needed = demand * (1 - p.demand_conservation * (supply < demand))
        met = np.minimum(supply / needed, 1.0) * 100
        supply_hist[:, w] = supply
        met_hist[:, w] = met
    avg_met = met_hist.mean(axis=1)
    short = (met_hist < 99.99).sum(axis=1)
    severe = (met_hist < 50).sum(axis=1)
    return {
        "time": list(range(W)),
        "time_label": "Week",
        "series": {"demand_met_pct": _band(met_hist), "supply": _band(supply_hist)},
        "summary": {
            "average_demand_met_pct": _stat(avg_met, 2),
            "weeks_with_shortage": _stat(short.astype(float), 1),
            "weeks_with_severe_shortage_below_50pct": _stat(severe.astype(float), 1),
            "probability_of_any_shortage": round(float((short > 0).mean()), 3),
        },
        "headline": {"label": "Average share of weekly demand met", "value": round(float(avg_met.mean()), 1), "unit": "%"},
        "units": "abstract units per week (demand = 100); the product decays and cannot be stockpiled",
    }


# --------------------------------------------------------------------------- 3. Licensing review pipeline (discrete event)
class LicensingPipelineParams(BaseModel):
    horizon_months: int = Field(60, ge=12, le=120, title="Horizon (months)")
    applications_per_year: float = Field(6, ge=1, le=30, title="Fictional applications per year")
    reviewers: int = Field(4, ge=1, le=20, title="Review teams")
    review_months_mean: float = Field(14, ge=2, le=48, title="Average technical review effort (team-months)")
    rai_probability: float = Field(0.5, ge=0, le=0.9, title="Chance a review needs another round of questions")
    pre_application_engagement: float = Field(0.0, ge=0, le=1, title="Pre-application engagement (0-1)")
    application_quality: float = Field(0.0, ge=0, le=1, title="Application completeness and quality (0-1)")
    digital_tools: float = Field(0.0, ge=0, le=1, title="Digital review tools and templates (0-1)")
    replications: int = Field(30, ge=10, le=200, title="Replications")


def _pipeline_once(p: LicensingPipelineParams, rng: np.random.Generator) -> tuple[np.ndarray, list[float]]:
    env = simpy.Environment()
    team = simpy.Resource(env, capacity=p.reviewers)
    horizon = float(p.horizon_months)
    in_review = np.zeros(p.horizon_months)
    durations: list[float] = []
    state = {"open": 0}
    effort = p.review_months_mean * (1 - 0.25 * p.digital_tools) * (1 - 0.2 * p.pre_application_engagement)
    rai = p.rai_probability * (1 - 0.5 * p.application_quality) * (1 - 0.4 * p.pre_application_engagement)

    def application():
        arrived = env.now
        state["open"] += 1
        rounds = 0
        while True:
            with team.request() as req:
                yield req
                yield env.timeout(rng.gamma(4.0, effort / 4.0) * (1.0 if rounds == 0 else 0.3))
            if rng.random() < rai and rounds < 4:
                rounds += 1
                yield env.timeout(rng.uniform(1, 3))  # applicant prepares responses
                continue
            break
        durations.append(env.now - arrived)
        state["open"] -= 1

    def arrivals():
        while True:
            yield env.timeout(rng.exponential(12.0 / p.applications_per_year))
            env.process(application())

    def sampler():
        for i in range(p.horizon_months):
            in_review[i] = state["open"]
            yield env.timeout(1.0)

    env.process(arrivals())
    env.process(sampler())
    env.run(until=horizon)
    return in_review, durations


def licensing_review_pipeline(p: LicensingPipelineParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    runs, all_d, finished = [], [], []
    for _ in range(p.replications):
        backlog, d = _pipeline_once(p, rng)
        runs.append(backlog)
        all_d.extend(d)
        finished.append(len(d))
    arr = np.array(runs)
    d = np.array(all_d) if all_d else np.array([float("nan")])
    util = p.applications_per_year / 12.0 * p.review_months_mean / p.reviewers
    mean_d = float(np.nanmean(d)) if all_d else None
    return {
        "time": list(range(p.horizon_months)),
        "time_label": "Month",
        "series": {"applications_in_review": _band(arr)},
        "summary": {
            "average_review_duration_months": round(mean_d, 1) if mean_d is not None else None,
            "p90_review_duration_months": round(float(np.percentile(d, 90)), 1) if all_d else None,
            "applications_completed_per_run": _stat(np.array(finished, dtype=float), 1),
            "peak_applications_in_review": _stat(arr.max(axis=1), 1),
            "nominal_team_utilisation": round(util, 2),
        },
        "headline": {"label": "Average time from submission to decision (fictional office)", "value": round(mean_d, 1) if mean_d is not None else None, "unit": "months"},
        "units": "fictional applications open at each month",
    }


# --------------------------------------------------------------------------- 4. Spent fuel storage capacity (system dynamics)
class StorageCapacityParams(BaseModel):
    horizon_years: int = Field(40, ge=10, le=80, title="Horizon (years)")
    pool_capacity: float = Field(100, ge=50, le=200, title="Pool capacity (abstract units)")
    initial_pool_fill: float = Field(0.7, ge=0, le=1, title="Initial pool fill (share)")
    discharge_per_year: float = Field(6, ge=1, le=20, title="Fuel discharged per year (abstract units)")
    reserve_margin: float = Field(0.2, ge=0, le=0.5, title="Pool space kept free as an operational reserve (share)")
    cask_loading_per_year: float = Field(6, ge=0, le=20, title="Dry cask loading capacity per year (abstract units)")
    min_cooling_years: float = Field(5, ge=2, le=15, title="Minimum pool cooling before transfer (years)")
    offsite_acceptance_year: int = Field(30, ge=0, le=80, title="Year offsite acceptance begins (0 = never)")
    offsite_rate_per_year: float = Field(4, ge=0, le=20, title="Offsite acceptance rate once begun (abstract units)")


def spent_fuel_storage_capacity(p: StorageCapacityParams, seed: int) -> dict[str, Any]:
    pool_cap = p.pool_capacity
    pool = pool_cap * p.initial_pool_fill
    # Cohorts in the pool by age (years since discharge); the initial inventory is spread evenly over 15 years.
    ages = {a: pool / 15 for a in range(15)}
    dry = 0.0
    offsite = 0.0
    t_out, pool_out, dry_out, free_out = [], [], [], []
    years_short = 0
    reserve = pool_cap * p.reserve_margin
    for year in range(p.horizon_years + 1):
        t_out.append(year)
        pool = sum(ages.values())
        pool_out.append(round(pool, 2)); dry_out.append(round(dry, 2)); free_out.append(round(pool_cap - pool, 2))
        if pool_cap - pool < reserve - 1e-9:
            years_short += 1
        if year == p.horizon_years:
            break
        # Move eligible (cooled) fuel to dry storage, oldest first, up to the loading capacity.
        room = p.cask_loading_per_year
        for a in sorted(ages, reverse=True):
            if a < p.min_cooling_years or room <= 0:
                continue
            moved = min(ages[a], room)
            ages[a] -= moved
            dry += moved
            room -= moved
        if p.offsite_acceptance_year and year >= p.offsite_acceptance_year:
            shipped = min(dry, p.offsite_rate_per_year)
            dry -= shipped
            offsite += shipped
        ages = {a + 1: v for a, v in ages.items() if v > 1e-9}
        ages[0] = ages.get(0, 0) + p.discharge_per_year
    min_free = min(free_out)
    return {
        "time": t_out,
        "time_label": "Year",
        "series": {"pool_inventory": {"mean": pool_out}, "dry_storage_inventory": {"mean": dry_out}, "free_pool_space": {"mean": free_out}},
        "summary": {
            "years_below_operational_reserve": years_short, "minimum_free_pool_space": round(min_free, 1),
            "dry_storage_at_end": round(dry, 1), "shipped_offsite_by_end": round(offsite, 1),
            "reserve_threshold": round(reserve, 1),
        },
        "headline": {"label": "Years in which free pool space is below the operational reserve", "value": years_short, "unit": "years"},
        "units": "abstract storage units (not assemblies, tonnes or any real inventory)",
        "deterministic": True,
    }


# --------------------------------------------------------------------------- 5. Emergency notification drill (Monte Carlo)
class NotificationDrillParams(BaseModel):
    runs: int = Field(500, ge=50, le=3000, title="Simulated drills")
    target_minutes: float = Field(15, ge=5, le=60, title="Notification time objective (minutes)")
    recognition_minutes: float = Field(5, ge=1, le=20, title="Average time to recognise and classify the event (minutes)")
    form_minutes: float = Field(4, ge=1, le=20, title="Average time to complete the notification message (minutes)")
    channel_failure_prob: float = Field(0.1, ge=0, le=0.6, title="Chance the primary communication channel fails")
    training_level: float = Field(0.5, ge=0, le=1, title="Training and drill frequency (0-1)")
    procedure_clarity: float = Field(0.5, ge=0, le=1, title="Procedure and template clarity (0-1)")
    redundant_channels: int = Field(1, ge=0, le=3, title="Backup communication channels")
    dedicated_communicator: bool = Field(False, title="Dedicated communicator on shift")


def emergency_notification_drill(p: NotificationDrillParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n = p.runs
    rec_mean = p.recognition_minutes * (1 - 0.4 * p.training_level)
    form_mean = p.form_minutes * (1 - 0.4 * p.procedure_clarity) * (0.8 if p.dedicated_communicator else 1.0)
    recognise = rng.gamma(3.0, rec_mean / 3.0, size=n)
    form = rng.gamma(3.0, form_mean / 3.0, size=n)
    transmit = rng.gamma(2.0, 0.75, size=n)
    total = recognise + form + transmit
    # Channel failures: each failed channel costs time to detect and switch; with no backup left, a long delay.
    remaining = np.full(n, p.redundant_channels)
    failed = rng.random(n) < p.channel_failure_prob
    switch = rng.gamma(2.0, 1.5 * (1 - 0.3 * p.training_level), size=n)
    no_backup_delay = rng.gamma(3.0, 6.0, size=n)
    total = total + np.where(failed & (remaining > 0), switch, 0.0) + np.where(failed & (remaining == 0), no_backup_delay, 0.0)
    # Errors in the message that must be corrected before acceptance.
    error_p = 0.15 * (1 - 0.6 * p.procedure_clarity) * (1 - 0.4 * p.training_level)
    errors = rng.random(n) < error_p
    total = total + np.where(errors, rng.gamma(2.0, 2.0, size=n), 0.0)
    minutes = np.arange(0, int(max(60, p.target_minutes * 3)) + 1)
    cdf = [(total <= m).mean() * 100 for m in minutes]
    met = float((total <= p.target_minutes).mean() * 100)
    return {
        "time": minutes.tolist(),
        "time_label": "Minutes after the event begins",
        "series": {"share_of_drills_notified_pct": {"mean": [round(x, 2) for x in cdf]}},
        "summary": {
            "notification_minutes": _stat(total, 2),
            "share_meeting_objective_pct": round(met, 1),
            "share_with_channel_failure_pct": round(float(failed.mean() * 100), 1),
            "share_with_message_errors_pct": round(float(errors.mean() * 100), 1),
        },
        "headline": {"label": "Drills completing notification within the objective", "value": round(met, 1), "unit": "%"},
        "units": "minutes in a fictional drill (illustrative objective, not a regulatory determination)",
    }


# --------------------------------------------------------------------------- registry and helpers
MODELS: dict[str, tuple[type[BaseModel], Any]] = {
    "fleet-availability": (FleetAvailabilityParams, fleet_availability),
    "isotope-supply-disruption": (IsotopeSupplyParams, isotope_supply_disruption),
    "licensing-review-pipeline": (LicensingPipelineParams, licensing_review_pipeline),
    "spent-fuel-storage-capacity": (StorageCapacityParams, spent_fuel_storage_capacity),
    "emergency-notification-drill": (NotificationDrillParams, emergency_notification_drill),
}
# Parameters that are defensive or administrative levers (highlighted in the UI and varied by the sensitivity analysis).
LEVERS = {
    "fleet-availability": ["maintenance_effectiveness", "spare_parts_readiness", "outage_planning"],
    "isotope-supply-disruption": ["producers", "reserve_capacity", "coordinated_scheduling", "demand_conservation"],
    "licensing-review-pipeline": ["reviewers", "pre_application_engagement", "application_quality", "digital_tools"],
    "spent-fuel-storage-capacity": ["cask_loading_per_year", "reserve_margin"],
    "emergency-notification-drill": ["training_level", "procedure_clarity", "redundant_channels"],
}


def parameter_schema(slug: str) -> list[dict[str, Any]]:
    cls, _ = MODELS[slug]
    out = []
    for name, f in cls.model_fields.items():
        meta = {type(x).__name__: x for x in f.metadata}
        lo = getattr(meta.get("Ge"), "ge", None)
        hi = getattr(meta.get("Le"), "le", None)
        is_int = f.annotation is int
        if f.annotation is bool:
            out.append({"name": name, "title": f.title or name, "type": "boolean", "default": f.default, "min": None, "max": None,
                        "step": None, "lever": name in LEVERS.get(slug, [])})
            continue
        out.append({"name": name, "title": f.title or name, "type": "integer" if is_int else "number", "default": f.default,
                    "min": lo, "max": hi, "step": 1 if is_int else (0.01 if (hi is not None and hi <= 1) else 0.5),
                    "lever": name in LEVERS.get(slug, [])})
    return out


def run_model(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    if slug not in MODELS:
        raise KeyError(slug)
    cls, fn = MODELS[slug]
    p = cls(**params)
    result = fn(p, int(seed))
    result.update({"model": slug, "seed": int(seed), "params": p.model_dump(), "synthetic": True,
                   "notice": "Synthetic, illustrative simulation on a fictional system. Not a prediction about any real plant, facility, company, regulator or supply chain."})
    return result


def _headline_number(result: dict[str, Any]) -> float | None:
    return result["headline"]["value"]


def sensitivity(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """One-at-a-time sensitivity of the headline result to each defensive lever (low / base / high)."""
    cls, _ = MODELS[slug]
    base_params = cls(**params)
    light = {"runs": 150, "replications": 12}
    def run(overrides: dict[str, Any]) -> float | None:
        merged = base_params.model_dump() | {k: v for k, v in light.items() if k in cls.model_fields} | overrides
        return _headline_number(run_model(slug, merged, seed))
    base_value = run({})
    rows = []
    for field in parameter_schema(slug):
        if not field["lever"]:
            continue
        name, lo, hi = field["name"], field["min"], field["max"]
        if field["type"] == "boolean":
            rows.append({"parameter": name, "title": field["title"], "low_setting": 0, "high_setting": 1,
                         "low_result": run({name: False}), "high_result": run({name: True})})
            continue
        cur = getattr(base_params, name)
        span = (hi - lo) * 0.25
        low_v, high_v = max(lo, cur - span), min(hi, cur + span)
        if field["type"] == "integer":
            low_v, high_v = int(round(low_v)), int(round(high_v))
        rows.append({"parameter": name, "title": field["title"], "low_setting": round(low_v, 3), "high_setting": round(high_v, 3),
                     "low_result": run({name: low_v}), "high_result": run({name: high_v})})
    rows.sort(key=lambda r: -abs((r["high_result"] or 0) - (r["low_result"] or 0)))
    return {"model": slug, "seed": seed, "base_result": base_value, "rows": rows, "synthetic": True,
            "method": "One-at-a-time: each defensive or administrative lever is moved a quarter of its allowed range down and up while everything else stays at your settings."}
