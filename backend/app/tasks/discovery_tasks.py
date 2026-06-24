"""Celery tasks for async discovery and enrichment jobs."""

import asyncio
import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import async_session_factory
from app.agents.pipeline import discovery_pipeline, PipelineState
from app.models.category import Category
from app.models.company import Company
from app.models.search import Search, SearchResult
from app.tasks import celery_app
from app.utils.validators import extract_domain

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Run async function from sync celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, name="discovery.run_search")
def run_search_task(self, search_id: str, city: str, category_name: str,
                    category_id: str, sub_category: str | None = None,
                    sub_category_id: str | None = None):
    """Execute the discovery + enrichment pipeline for a search."""
    logger.info("Starting search task %s: %s in %s", search_id, category_name, city)

    async def _execute():
        async with async_session_factory() as db:
            try:
                # Update search status
                search = await db.get(Search, uuid.UUID(search_id))
                if search:
                    search.status = "running"
                    search.job_id = self.request.id
                    await db.commit()

                # Run pipeline
                initial_state: PipelineState = {
                    "city": city,
                    "category": category_name,
                    "category_id": category_id,
                    "sub_category": sub_category,
                    "sub_category_id": sub_category_id,
                    "candidates": [],
                    "enriched_companies": [],
                    "errors": [],
                    "status": "started",
                }

                result = await discovery_pipeline.ainvoke(initial_state)
                enriched = result.get("enriched_companies", [])

                # Save to database
                company_count = 0
                for data in enriched:
                    # Check for existing company by name + city (dedup)
                    existing = await db.execute(
                        select(Company).where(
                            Company.name == data.get("name"),
                            Company.city == data.get("city"),
                        )
                    )
                    company = existing.scalar_one_or_none()

                    if company:
                        # Update existing record
                        for key, value in data.items():
                            if key not in ("company_id",) and value is not None:
                                if hasattr(company, key):
                                    setattr(company, key, value)
                    else:
                        company = Company(
                            name=data.get("name", "Unknown"),
                            category_id=uuid.UUID(data["category_id"]) if data.get("category_id") else None,
                            sub_category_id=uuid.UUID(data["sub_category_id"]) if data.get("sub_category_id") else None,
                            business_type=data.get("business_type"),
                            description=data.get("description"),
                            address=data.get("address"),
                            area=data.get("area"),
                            city=data.get("city"),
                            state=data.get("state"),
                            country=data.get("country", "India"),
                            pincode=data.get("pincode"),
                            phone_primary=data.get("phone_primary"),
                            phone_secondary=data.get("phone_secondary"),
                            whatsapp=data.get("whatsapp"),
                            email_main=data.get("email_main"),
                            email_sales=data.get("email_sales"),
                            email_support=data.get("email_support"),
                            website_url=data.get("website_url"),
                            domain=data.get("domain") or extract_domain(data.get("website_url", "")),
                            linkedin_url=data.get("linkedin_url"),
                            facebook_url=data.get("facebook_url"),
                            instagram_url=data.get("instagram_url"),
                            x_url=data.get("x_url"),
                            youtube_url=data.get("youtube_url"),
                            google_rating=data.get("google_rating"),
                            google_review_count=data.get("google_review_count"),
                            google_maps_link=data.get("google_maps_link"),
                            business_status=data.get("business_status", "active"),
                            opening_hours=data.get("opening_hours"),
                            services=data.get("services"),
                            products=data.get("products"),
                            enrichment_status=data.get("enrichment_status", "pending"),
                            field_sources=data.get("field_sources"),
                            last_enriched_at=datetime.now(timezone.utc),
                        )
                        db.add(company)

                    await db.flush()

                    # Link to search result
                    sr = SearchResult(
                        search_id=uuid.UUID(search_id),
                        company_id=company.company_id,
                        rank_position=company_count,
                    )
                    db.add(sr)
                    company_count += 1

                # Update search status
                search = await db.get(Search, uuid.UUID(search_id))
                if search:
                    search.status = "completed"
                    search.result_count = company_count

                await db.commit()
                logger.info("Search %s completed: %d companies", search_id, company_count)
                return {"status": "completed", "result_count": company_count}

            except Exception as e:
                logger.error("Search task %s failed: %s", search_id, e)
                await db.rollback()
                search = await db.get(Search, uuid.UUID(search_id))
                if search:
                    search.status = "failed"
                    await db.commit()
                raise

    return _run_async(_execute())
