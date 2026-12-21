"""Ingestion parsers (pure functions), simulations and assessment scoring."""
import pytest

from atlas_analytics.assessment import score
from atlas_ingestion.eia import aggregate_outages, derive_nuclear_share, parse_capacity, parse_generation
from atlas_ingestion.ember import parse_ember
from atlas_ingestion.openalex import parse_work
from atlas_ingestion.qcew import parse_qcew
from atlas_simulation.models import MODELS, parameter_schema, run_model, sensitivity


def test_eia_generation_keeps_states_and_nation_only_and_computes_share_from_published_values():
    rows = [
        {"period": "2024", "location": "IL", "sectorid": "99", "fueltypeid": "NUC", "generation": "100"},
        {"period": "2024", "location": "IL", "sectorid": "99", "fueltypeid": "ALL", "generation": "200"},
        {"period": "2024", "location": "IL", "sectorid": "1", "fueltypeid": "NUC", "generation": "90"},     # one sector only: ignored
        {"period": "2024", "location": "MAT", "sectorid": "99", "fueltypeid": "NUC", "generation": "5"},    # census division: ignored
        {"period": "2024", "location": "VT", "sectorid": "99", "fueltypeid": "NUC", "generation": None},
        {"period": "2024", "location": "VT", "sectorid": "99", "fueltypeid": "ALL", "generation": "2000"},
        {"period": "2024", "location": "US", "sectorid": "99", "fueltypeid": "XYZ", "generation": "1"},     # unrequested fuel: ignored
    ]
    recs = parse_generation(rows)
    assert {(r.region_code, r.entity_key) for r in recs} == {("17", "energy_source:nuclear"), ("17", "energy_source:all"),
                                                             ("50", "energy_source:nuclear"), ("50", "energy_source:all")}
    vt = next(r for r in recs if r.region_code == "50" and r.entity_key == "energy_source:nuclear")
    assert vt.value is None and vt.suppression_status == "not_available"          # missing is missing, never zero
    share = {r.region_code: r for r in derive_nuclear_share(recs)}
    assert share["17"].value == 50.0 and "Computed by the Atlas" in share["17"].coverage
    assert share["50"].value is None and share["50"].suppression_status == "not_available"


def test_eia_capacity_uses_all_producers_nuclear_only():
    rows = [{"period": "2024", "stateId": "SC", "energysourceid": "NUC", "producertypeid": "TOT", "capability": "6500.5"},
            {"period": "2024", "stateId": "SC", "energysourceid": "NUC", "producertypeid": "IPP", "capability": "1"},
            {"period": "2024", "stateId": "SC", "energysourceid": "NG", "producertypeid": "TOT", "capability": "1"}]
    recs = parse_capacity(rows)
    assert len(recs) == 1 and recs[0].region_code == "45" and recs[0].value == 6500.5 and recs[0].unit == "MW"


def test_outages_are_fleet_wide_monthly_means_and_incomplete_months_are_withheld():
    full = [{"period": f"2026-01-{d:02d}", "capacity": "100", "outage": str(d), "percentOutage": str(d)} for d in range(1, 32)]
    partial = [{"period": f"2026-02-{d:02d}", "capacity": "100", "outage": "5", "percentOutage": "5"} for d in range(1, 6)]
    recs = aggregate_outages(full + partial)
    assert all(r.entity_key == "fleet:us-nuclear" and r.region_code == "US" for r in recs)      # never a unit or plant
    jan = next(r for r in recs if r.period == "2026-01" and r.metric == "fleet-outage-percent")
    assert jan.value == 16.0 and jan.period_type == "month"
    feb = [r for r in recs if r.period == "2026-02"]
    assert feb and all(r.value is None and r.suppression_status == "not_available" for r in feb)


EMBER = """Area,ISO 3 code,Year,Area type,Electricity source,Generation (TWh),Share of generation (%),Capacity (GW)
France,FRA,2024,Country or economy,Nuclear,361.7,67.3,61.4
France,FRA,2024,Country or economy,Coal,1,0.1,1
World,,2024,Region,Nuclear,2768,9.0,
France,FRA,1990,Country or economy,Nuclear,300,75,60
"""


def test_ember_parser_keeps_nuclear_national_and_world_rows_as_published():
    recs = parse_ember(EMBER)
    fr = {r.metric: r for r in recs if r.region_code == "C-FRA"}
    assert fr["international-nuclear-share"].value == 67.3 and fr["international-nuclear-generation"].unit == "TWh"
    world_cap = next(r for r in recs if r.region_code == "W-WORLD" and r.metric == "international-nuclear-capacity")
    assert world_cap.value is None and world_cap.suppression_status == "not_available"
    assert all(r.period == "2024" for r in recs)                                       # before start_year: dropped


QCEW = """area_fips,own_code,industry_code,agglvl_code,size_code,year,qtr,disclosure_code,annual_avg_estabs,annual_avg_emplvl,total_annual_wages,avg_annual_pay
US000,5,221113,14,0,2025,A,,194,37253,6688000000,179550
US000,1,221113,14,0,2025,A,,20,8000,1,1
17000,5,221113,54,0,2025,A,,12,5000,900000000,180000
47000,5,221113,54,0,2025,A,N,1,0,0,0
17031,5,221113,74,0,2025,A,,3,100,1,1
US000,3,221113,14,0,2025,A,,1,1,1,1
"""


def test_qcew_parser_keeps_ownership_separate_drops_counties_and_marks_withheld_cells_missing():
    recs = parse_qcew(QCEW, 2025)
    assert {r.region_code for r in recs} == {"US", "17", "47"}                          # county 17031 is finer than state: dropped
    keys = {r.entity_key for r in recs}
    assert keys == {"naics:221113:private", "naics:221113:federal"}                     # local government ownership is not requested
    us_emp = next(r for r in recs if r.region_code == "US" and r.metric == "employment" and r.entity_key.endswith("private"))
    assert us_emp.value == 37253
    tn = {r.metric: r for r in recs if r.region_code == "47"}
    assert tn["employment"].value is None and tn["employment"].suppression_status == "suppressed_by_source"
    assert tn["establishments"].value == 1


def test_openalex_parser_keeps_only_bibliographic_metadata():
    w = {"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1/x", "title": "Isotope supply", "publication_year": 2024, "cited_by_count": 3,
         "primary_location": {"source": {"display_name": "J"}}, "authorships": [{"author": {"display_name": "A"}}], "open_access": {"is_oa": True}}
    rec = parse_work(w, "isotopes", "q")
    assert rec is not None and rec["title"] == "Isotope supply" and rec["openalex_id"] == "W1" and "abstract_inverted_index" not in rec


def test_every_simulation_is_reproducible_and_labelled_synthetic():
    for slug in MODELS:
        a, b, c = run_model(slug, {}, 7), run_model(slug, {}, 7), run_model(slug, {}, 8)
        assert a["series"] == b["series"] and a["summary"] == b["summary"], slug
        assert a["synthetic"] is True and "synthetic" in a["notice"].lower()
        assert a["seed"] == 7 and a["headline"]["label"]
        if slug != "spent-fuel-storage-capacity":           # the stock-and-flow storage model is deterministic
            assert a["series"] != c["series"], slug
        assert "not a prediction" in a["notice"].lower()


def test_simulation_parameters_are_bounded_and_levers_are_defensive():
    for slug in MODELS:
        schema = parameter_schema(slug)
        numeric = [p for p in schema if p["type"] != "boolean"]
        assert numeric and all(p["min"] <= p["default"] <= p["max"] for p in numeric)
        with pytest.raises(Exception):
            run_model(slug, {numeric[0]["name"]: numeric[0]["max"] * 1000 + 1e9}, 1)
        s = sensitivity(slug, {}, 3)
        levers = {p["name"] for p in schema if p["lever"]}
        assert {r["parameter"] for r in s["rows"]} <= levers and s["rows"]


def test_defensive_levers_move_results_in_the_expected_direction():
    def h(slug, **p):
        return run_model(slug, p, 11)["headline"]["value"]
    assert h("isotope-supply-disruption", reserve_capacity=0.6) >= h("isotope-supply-disruption", reserve_capacity=0)
    assert h("spent-fuel-storage-capacity", cask_loading_per_year=12) <= h("spent-fuel-storage-capacity", cask_loading_per_year=1)
    assert h("emergency-notification-drill", training_level=0.95) >= h("emergency-notification-drill", training_level=0.3)


def test_simulation_catalogue_is_the_nuclear_set():
    assert set(MODELS) == {"fleet-availability", "isotope-supply-disruption", "licensing-review-pipeline", "spent-fuel-storage-capacity",
                           "emergency-notification-drill"}


TEMPLATE = {"scale": [{"level": i, "name": n} for i, n in enumerate(["Not assessed", "Initial", "Developing", "Defined", "Managed", "Continuously improving"])],
            "disclaimer": "educational", "domains": [
                {"key": "a", "name": "A", "practices": [{"key": "a1", "text": "A1", "evidence": "doc"}, {"key": "a2", "text": "A2"}]},
                {"key": "b", "name": "B", "practices": [{"key": "b1", "text": "B1"}]}]}


def test_assessment_scoring_treats_unrated_as_missing_not_zero():
    r = score(TEMPLATE, {"a1": {"level": 4, "evidence_checked": True}, "ghost": {"level": 5}})
    a, b = r["domains"]
    assert a["average"] == 4 and a["assessed"] == 1          # a2 is unrated and excluded, not averaged in as 0
    assert b["average"] is None and b["level_name"] == "Not assessed"
    assert r["overall"] == 4 and r["completion"]["assessed"] == 1 and r["completion"]["practices"] == 3
    empty = score(TEMPLATE, {})
    assert empty["overall"] is None and all(not v for v in empty["roadmap"].values())


def test_assessment_roadmap_prioritises_lowest_practices():
    r = score(TEMPLATE, {"a1": {"level": 1}, "a2": {"level": 2}, "b1": {"level": 3}})
    assert [x["practice"] for x in r["roadmap"]["Now"]] == ["A1"]
    assert [x["practice"] for x in r["roadmap"]["Next"]] == ["A2"]
    assert [x["practice"] for x in r["roadmap"]["Later"]] == ["B1"]
