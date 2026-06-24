import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.category import Category
from app.models.user import User
from app.schemas.company import CompanyListOut, CompanyOut
from app.schemas.search import SearchJobStatus, SearchOut, SearchRequest
from app.services.search_service import (
    create_search,
    get_search,
    get_search_history,
    get_search_results,
)
from app.tasks.discovery_tasks import run_search_task
from app.utils.deps import get_current_user

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchOut)
async def submit_search(
    request: SearchRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Submit a city+category search; dispatches discovery job."""
    # Validate category
    cat_result = await db.execute(
        select(Category).where(Category.category_id == request.category_id)
    )
    category = cat_result.scalar_one_or_none()
    if not category:
        raise HTTPException(status_code=400, detail="Invalid category")

    sub_category_name = None
    if request.sub_category_id:
        sub_result = await db.execute(
            select(Category).where(Category.category_id == request.sub_category_id)
        )
        sub_cat = sub_result.scalar_one_or_none()
        sub_category_name = sub_cat.name if sub_cat else None

    search = await create_search(
        db=db,
        org_id=user.org_id,
        user_id=user.user_id,
        city=request.city,
        category_id=request.category_id,
        sub_category_id=request.sub_category_id,
        filters=request.filters,
    )
    await db.commit()

    # Dispatch async discovery task
    task = run_search_task.delay(
        search_id=str(search.search_id),
        city=request.city,
        category_name=category.name,
        category_id=str(request.category_id),
        sub_category=sub_category_name,
        sub_category_id=str(request.sub_category_id) if request.sub_category_id else None,
    )

    search.job_id = task.id
    search.status = "running"
    await db.commit()

    return SearchOut.model_validate(search)


@router.get("/{search_id}/status", response_model=SearchJobStatus)
async def get_search_status(
    search_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Check the status of a search job."""
    search = await get_search(db, search_id)
    if not search or search.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Search not found")

    return SearchJobStatus(
        search_id=search.search_id,
        status=search.status,
        result_count=search.result_count,
        message=f"Search {search.status}",
    )


@router.get("/{search_id}/results", response_model=CompanyListOut)
async def get_results(
    search_id: uuid.UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    sort_by: str = Query("rank_position"),
    min_rating: float | None = None,
    has_website: bool | None = None,
    has_email: bool | None = None,
    has_phone: bool | None = None,
    business_status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Fetch paginated results for a search job."""
    search = await get_search(db, search_id)
    if not search or search.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Search not found")

    filters = {}
    if min_rating is not None:
        filters["min_rating"] = min_rating
    if has_website is not None:
        filters["has_website"] = has_website
    if has_email is not None:
        filters["has_email"] = has_email
    if has_phone is not None:
        filters["has_phone"] = has_phone
    if business_status:
        filters["business_status"] = business_status

    companies, total = await get_search_results(
        db, search_id, page=page, page_size=page_size,
        sort_by=sort_by, filters=filters if filters else None,
    )

    return CompanyListOut(
        companies=[CompanyOut.model_validate(c) for c in companies],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/history", response_model=dict)
async def search_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Get search history for the organization."""
    searches, total = await get_search_history(db, user.org_id, page, page_size)
    return {
        "searches": [SearchOut.model_validate(s) for s in searches],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
