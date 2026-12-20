"""BLS Quarterly Census of Employment and Wages (QCEW) open data: NAICS 221113 Nuclear Electric Power Generation.

Annual averages by state and for the nation, kept separately by ownership (private and federal government:
the Tennessee Valley Authority is a federal corporation). Values the BLS withholds for confidentiality
(disclosure code ``N``) are stored as missing - never as zero - with ``suppressed_by_source``.
"""
from __future__ import annotations

import csv
import io
from datetime import date

from .core import ObservationRecord, RateLimiter, Snapshot, http_client, request_with_retry
from .regions import STATE_FIPS

URL = "https://data.bls.gov/cew/data/api/{year}/a/industry/{naics}.csv"
NAICS = {"221113": "Nuclear electric power generation"}
OWNERSHIP = {"5": "private", "1": "federal"}
FIELDS = (  # csv column -> (metric, unit)
    ("annual_avg_estabs", "establishments", "establishments"),
    ("annual_avg_emplvl", "employment", "employees"),
    ("total_annual_wages", "total-annual-wages", "USD"),
    ("avg_annual_pay", "average-annual-pay", "USD"),
)


def parse_qcew(text: str, year: int) -> list[ObservationRecord]:
    out: list[ObservationRecord] = []
    for r in csv.DictReader(io.StringIO(text)):
        naics, own, area = r.get("industry_code", ""), r.get("own_code", ""), r.get("area_fips", "")
        if naics not in NAICS or own not in OWNERSHIP or r.get("size_code") != "0":
            continue
        if area == "US000":
            region = "US"
        elif area.endswith("000") and area[:2] in STATE_FIPS:
            region = area[:2]
        else:
            continue  # counties and metropolitan areas are finer than the Atlas publishes
        withheld = (r.get("disclosure_code") or "").strip() == "N"
        key = f"naics:{naics}:{OWNERSHIP[own]}"
        label = f"{NAICS[naics]} ({OWNERSHIP[own]} ownership)"
        for col, metric, unit in FIELDS:
            raw = (r.get(col) or "").strip()
            hidden = withheld and metric != "establishments"   # BLS still publishes establishment counts for withheld cells
            v = None if hidden or raw == "" else float(raw)
            out.append(ObservationRecord(
                metric=metric, entity_type="industry", entity_key=key, entity_label=label, region_code=region, period=str(year), unit=unit,
                value=v, suppression_status="suppressed_by_source" if hidden else ("none" if v is not None else "not_available"),
                coverage=f"BLS QCEW annual averages, NAICS {naics}, ownership code {own} ({OWNERSHIP[own]}), all establishment sizes.",
                note="Withheld by BLS to protect confidentiality (disclosure code N); not zero." if hidden else None))
    return out


def fetch(years: range | None = None) -> Snapshot:
    years = years or range(date.today().year - 7, date.today().year)
    today = date.today()
    snap = Snapshot(dataset="bls-qcew-nuclear", adapter="qcew", version_label=today.isoformat(), retrieved_at=today)
    lim = RateLimiter(2)
    with http_client(60) as c:
        for year in years:
            for naics in NAICS:
                url = URL.format(year=year, naics=naics)
                lim.wait()
                try:
                    text = request_with_retry(c, "GET", url, retries=2).text
                except Exception as exc:
                    snap.notes.append(f"{year}: not available ({type(exc).__name__}); later years are published with a lag of about six months.")
                    continue
                if not text.startswith('"area_fips"'):
                    snap.notes.append(f"{year}: no annual file published yet.")
                    continue
                snap.source_urls.append(url)
                snap.records.extend(parse_qcew(text, year))
    snap.notes.append("Establishment counts are published even when employment and wages are withheld; withheld values are stored as missing.")
    return snap
