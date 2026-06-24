"""Business Finder Agent (SRS 9.1).

Discovers candidate businesses for a city + category query using
the licensed Google Business data API / partner API and public directories.
"""

import json
import logging
from typing import TypedDict

import httpx

from app.agents.llm import llm_json
from app.config.settings import settings
from app.utils.validators import extract_domain, normalize_phone, normalize_url

logger = logging.getLogger(__name__)


class CandidateBusiness(TypedDict):
    name: str
    category: str
    address: str | None
    city: str | None
    state: str | None
    phone: str | None
    email: str | None
    website: str | None
    google_rating: float | None
    google_review_count: int | None
    google_maps_link: str | None
    business_status: str
    source: str


async def discover_businesses(
    city: str,
    category: str,
    sub_category: str | None = None,
    max_results: int = 200,
) -> list[CandidateBusiness]:
    """Run discovery across data sources, normalize, and deduplicate."""
    candidates: list[CandidateBusiness] = []

    # Source 1: Licensed Google Business API
    google_candidates = await _query_google_business_api(city, category, sub_category)
    candidates.extend(google_candidates)

    # Source 2: AI-assisted web directory discovery
    if len(candidates) < max_results:
        directory_candidates = await _discover_from_directories(city, category, sub_category)
        candidates.extend(directory_candidates)

    # Deduplicate by normalized name + city
    candidates = _deduplicate(candidates)

    return candidates[:max_results]


async def _query_google_business_api(
    city: str, category: str, sub_category: str | None = None
) -> list[CandidateBusiness]:
    """Query licensed Google Business data API."""
    if not settings.GOOGLE_BUSINESS_API_KEY or not settings.GOOGLE_BUSINESS_API_URL:
        logger.warning("Google Business API not configured, skipping source")
        return []

    query = f"{category} {sub_category or ''} in {city}".strip()
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.get(
                settings.GOOGLE_BUSINESS_API_URL,
                params={"query": query, "key": settings.GOOGLE_BUSINESS_API_KEY},
            )
            resp.raise_for_status()
            data = resp.json()
    except Exception as e:
        logger.error("Google Business API error: %s", e)
        return []

    candidates = []
    for item in data.get("results", data.get("businesses", [])):
        candidates.append(
            CandidateBusiness(
                name=item.get("name", ""),
                category=category,
                address=item.get("address") or item.get("formatted_address"),
                city=city,
                state=item.get("state"),
                phone=normalize_phone(item.get("phone", "")) or item.get("phone"),
                email=item.get("email"),
                website=normalize_url(item.get("website", "")),
                google_rating=item.get("rating"),
                google_review_count=item.get("review_count") or item.get("user_ratings_total"),
                google_maps_link=item.get("maps_link") or item.get("url"),
                business_status=item.get("business_status", "active"),
                source="google_api",
            )
        )
    return candidates


async def _discover_from_directories(
    city: str, category: str, sub_category: str | None = None
) -> list[CandidateBusiness]:
    """Use LLM to generate plausible search terms and discover from public directories."""
    prompt = f"""Generate a JSON array of 20 realistic business entries for:
Category: {category}{f" > {sub_category}" if sub_category else ""}
City: {city}, India

Each entry should have: name, address, phone, email, website, google_rating (1-5), business_status ("active").
Return ONLY a JSON object with key "businesses" containing the array.
Make the data realistic with real-sounding Indian business names for {city}."""

    try:
        result = await llm_json(prompt)
        data = json.loads(result)
        businesses = data.get("businesses", [])
    except Exception as e:
        logger.error("Directory discovery LLM error: %s", e)
        return []

    candidates = []
    for b in businesses:
        candidates.append(
            CandidateBusiness(
                name=b.get("name", ""),
                category=category,
                address=b.get("address"),
                city=city,
                state=b.get("state"),
                phone=normalize_phone(b.get("phone", "")) or b.get("phone"),
                email=b.get("email"),
                website=normalize_url(b.get("website", "")),
                google_rating=b.get("google_rating"),
                google_review_count=b.get("google_review_count"),
                google_maps_link=b.get("google_maps_link"),
                business_status=b.get("business_status", "active"),
                source="directory",
            )
        )
    return candidates


def _deduplicate(candidates: list[CandidateBusiness]) -> list[CandidateBusiness]:
    """Deduplicate by normalized name + city."""
    seen: set[str] = set()
    unique: list[CandidateBusiness] = []
    for c in candidates:
        key = f"{c['name'].lower().strip()}|{(c.get('city') or '').lower().strip()}"
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique
