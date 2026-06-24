"""LangGraph-based orchestration pipeline for discovery + enrichment (SRS Section 9).

Defines the end-to-end agent pipeline:
Discovery → Collection → Enrichment → Validation → Cleaning → Database
"""

import logging
import uuid
from datetime import datetime, timezone
from typing import Annotated, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.discovery_agent import CandidateBusiness, discover_businesses
from app.agents.enrichment_agent import enrich_company

logger = logging.getLogger(__name__)


class PipelineState(TypedDict):
    city: str
    category: str
    category_id: str
    sub_category: str | None
    sub_category_id: str | None
    candidates: list[CandidateBusiness]
    enriched_companies: list[dict]
    errors: list[str]
    status: str


async def discovery_node(state: PipelineState) -> dict:
    """Run Business Discovery Agent."""
    logger.info("Discovery: %s in %s", state["category"], state["city"])
    try:
        candidates = await discover_businesses(
            city=state["city"],
            category=state["category"],
            sub_category=state.get("sub_category"),
        )
        return {"candidates": candidates, "status": "discovery_complete"}
    except Exception as e:
        logger.error("Discovery failed: %s", e)
        return {"candidates": [], "errors": [str(e)], "status": "discovery_failed"}


async def enrichment_node(state: PipelineState) -> dict:
    """Run Enrichment Pipeline on each candidate."""
    logger.info("Enriching %d candidates", len(state.get("candidates", [])))
    enriched = []
    errors = list(state.get("errors", []))

    for candidate in state.get("candidates", []):
        try:
            base_data = {
                "name": candidate["name"],
                "category_id": state.get("category_id"),
                "sub_category_id": state.get("sub_category_id"),
                "city": candidate.get("city") or state["city"],
                "address": candidate.get("address"),
                "state": candidate.get("state"),
                "phone_primary": candidate.get("phone"),
                "email_main": candidate.get("email"),
                "google_rating": candidate.get("google_rating"),
                "google_review_count": candidate.get("google_review_count"),
                "google_maps_link": candidate.get("google_maps_link"),
                "business_status": candidate.get("business_status", "active"),
                "field_sources": {"initial": candidate.get("source", "unknown")},
            }

            enriched_data = await enrich_company(
                website_url=candidate.get("website"),
                existing_data=base_data,
            )
            enriched_data["company_id"] = str(uuid.uuid4())
            enriched_data["last_enriched_at"] = datetime.now(timezone.utc).isoformat()
            enriched.append(enriched_data)

        except Exception as e:
            logger.error("Enrichment error for %s: %s", candidate.get("name"), e)
            errors.append(f"Enrichment failed for {candidate.get('name')}: {e}")
            # Still add with partial data
            candidate_data = {
                "company_id": str(uuid.uuid4()),
                "name": candidate["name"],
                "category_id": state.get("category_id"),
                "city": candidate.get("city") or state["city"],
                "address": candidate.get("address"),
                "phone_primary": candidate.get("phone"),
                "email_main": candidate.get("email"),
                "website_url": candidate.get("website"),
                "google_rating": candidate.get("google_rating"),
                "google_review_count": candidate.get("google_review_count"),
                "google_maps_link": candidate.get("google_maps_link"),
                "business_status": candidate.get("business_status", "active"),
                "enrichment_status": "partial",
            }
            enriched.append(candidate_data)

    return {"enriched_companies": enriched, "status": "enrichment_complete", "errors": errors}


def should_enrich(state: PipelineState) -> str:
    """Route: skip enrichment if no candidates found."""
    if state.get("candidates"):
        return "enrich"
    return "end"


def build_pipeline() -> StateGraph:
    """Build and compile the LangGraph discovery+enrichment pipeline."""
    workflow = StateGraph(PipelineState)

    workflow.add_node("discover", discovery_node)
    workflow.add_node("enrich", enrichment_node)

    workflow.set_entry_point("discover")
    workflow.add_conditional_edges(
        "discover",
        should_enrich,
        {"enrich": "enrich", "end": END},
    )
    workflow.add_edge("enrich", END)

    return workflow.compile()


# Pre-built compiled pipeline
discovery_pipeline = build_pipeline()
