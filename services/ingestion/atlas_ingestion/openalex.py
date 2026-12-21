"""OpenAlex works metadata for the Research Intelligence module."""
from __future__ import annotations

from datetime import date

from sector_core.settings import get_settings

from .core import RateLimiter, Snapshot, http_client, request_with_retry

API = "https://api.openalex.org/works"
QUERIES = {  # OpenAlex title search expressions (quoted phrases, boolean operators)
    "Advanced reactors": '"small modular reactor" OR "small modular reactors" OR "advanced nuclear reactor" OR "Generation IV"',
    "Nuclear safety": '"nuclear power plant" AND ("probabilistic safety assessment" OR "probabilistic risk assessment" OR "severe accident")',
    "Nuclear cybersecurity": '("nuclear power plant" OR "nuclear facility") AND (cybersecurity OR "cyber security")',
    "Nuclear medicine": 'radiopharmaceutical OR radiopharmaceuticals OR theranostics OR "radioligand therapy"',
    "Radioactive waste": '"radioactive waste" AND (disposal OR repository)',
    "Spent fuel management": '"spent nuclear fuel" OR "used nuclear fuel"',
    "Radiation protection": '"radiation protection" OR "occupational radiation exposure"',
    "Medical isotope supply": '"molybdenum-99" OR "Mo-99" OR "99Mo" OR "medical isotope" OR "medical radioisotope"',
    "Nuclear energy and climate": '"nuclear energy" AND (decarbonization OR "climate change" OR "low-carbon")',
    "Fusion energy": '"fusion energy" OR "fusion power plant" OR tokamak',
}
FIELDS = "id,doi,title,publication_year,cited_by_count,primary_location,authorships,open_access,topics,type"


def parse_work(w: dict, theme: str, query: str) -> dict | None:
    if not w.get("title") or not w.get("id"):
        return None
    loc = w.get("primary_location") or {}
    return {
        "openalex_id": w["id"].rsplit("/", 1)[-1], "doi": w.get("doi"), "title": w["title"], "year": w.get("publication_year"),
        "venue": ((loc.get("source") or {}).get("display_name")), "cited_by_count": w.get("cited_by_count"),
        "authors": [a["author"]["display_name"] for a in (w.get("authorships") or [])[:8] if a.get("author", {}).get("display_name")],
        "topics": [t["display_name"] for t in (w.get("topics") or [])[:3]],
        "is_open_access": (w.get("open_access") or {}).get("is_oa"),
        "url": w.get("doi") or w["id"], "theme": theme, "query": query,
    }


def fetch(per_query: int = 15) -> Snapshot:
    snap = Snapshot(dataset="openalex-nuclear-sector-works", adapter="openalex", version_label=date.today().isoformat(),
                    retrieved_at=date.today(), source_urls=[API])
    key = get_settings().openalex_api_key
    limiter = RateLimiter(2)
    works: dict[str, dict] = {}
    with http_client(60) as client:
        for theme, q in QUERIES.items():
            limiter.wait()
            params = {"per-page": per_query, "select": FIELDS, "sort": "cited_by_count:desc",
                      "filter": f"title.search:{q},type:article|review|book-chapter,from_publication_date:2005-01-01"}
            if key:
                params["api_key"] = key
            try:
                data = request_with_retry(client, "GET", API, params=params, retries=2).json()
            except Exception as exc:  # budget exhausted or network issue: keep what we have, record the gap
                snap.notes.append(f"{theme}: request failed ({type(exc).__name__})")
                continue
            for w in data.get("results", []):
                rec = parse_work(w, theme, q)
                if rec and rec["openalex_id"] not in works:
                    works[rec["openalex_id"]] = rec
    snap.extra["works"] = list(works.values())
    snap.notes.append("Ranked by citation count within each fixed query; inclusion is automated and not an endorsement.")
    return snap
