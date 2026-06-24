import uuid
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.company import Company
from app.models.search import Search, SearchResult
from app.schemas.search import SearchOut


async def create_search(
    db: AsyncSession,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    city: str,
    category_id: uuid.UUID,
    sub_category_id: uuid.UUID | None = None,
    filters: dict | None = None,
) -> Search:
    search = Search(
        org_id=org_id,
        user_id=user_id,
        city=city.strip().title(),
        category_id=category_id,
        sub_category_id=sub_category_id,
        filters=filters,
        status="pending",
    )
    db.add(search)
    await db.flush()
    return search


async def get_search(db: AsyncSession, search_id: uuid.UUID) -> Search | None:
    result = await db.execute(
        select(Search).where(Search.search_id == search_id)
    )
    return result.scalar_one_or_none()


async def get_search_results(
    db: AsyncSession,
    search_id: uuid.UUID,
    page: int = 1,
    page_size: int = 25,
    sort_by: str = "rank_position",
    filters: dict | None = None,
) -> tuple[list[Company], int]:
    base_query = (
        select(Company)
        .join(SearchResult, SearchResult.company_id == Company.company_id)
        .where(SearchResult.search_id == search_id)
    )

    # Apply filters
    if filters:
        if filters.get("min_rating"):
            base_query = base_query.where(Company.google_rating >= filters["min_rating"])
        if filters.get("has_website"):
            base_query = base_query.where(Company.website_url.isnot(None))
        if filters.get("has_email"):
            base_query = base_query.where(Company.email_main.isnot(None))
        if filters.get("has_phone"):
            base_query = base_query.where(Company.phone_primary.isnot(None))
        if filters.get("business_status"):
            base_query = base_query.where(Company.business_status == filters["business_status"])

    # Count total
    count_query = select(func.count()).select_from(base_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Sort
    sort_map = {
        "rank_position": SearchResult.rank_position,
        "rating": Company.google_rating.desc(),
        "reviews": Company.google_review_count.desc(),
        "name": Company.name,
        "date_discovered": Company.created_at.desc(),
    }
    order_clause = sort_map.get(sort_by, SearchResult.rank_position)
    base_query = base_query.order_by(order_clause)

    # Paginate
    offset = (page - 1) * page_size
    base_query = base_query.offset(offset).limit(page_size)

    result = await db.execute(base_query)
    companies = list(result.scalars().all())
    return companies, total


async def get_search_history(
    db: AsyncSession,
    org_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Search], int]:
    count_result = await db.execute(
        select(func.count()).select_from(Search).where(Search.org_id == org_id)
    )
    total = count_result.scalar() or 0

    result = await db.execute(
        select(Search)
        .where(Search.org_id == org_id)
        .order_by(Search.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    searches = list(result.scalars().all())
    return searches, total


async def update_search_status(
    db: AsyncSession,
    search_id: uuid.UUID,
    status: str,
    result_count: int | None = None,
    job_id: str | None = None,
) -> None:
    search = await get_search(db, search_id)
    if search:
        search.status = status
        if result_count is not None:
            search.result_count = result_count
        if job_id is not None:
            search.job_id = job_id
        await db.flush()
