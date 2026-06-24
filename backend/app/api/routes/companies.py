import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.config.database import get_db
from app.models.company import Company
from app.models.contact import Contact
from app.models.user import User
from app.schemas.company import CompanyListOut, CompanyOut, ContactOut
from app.utils.deps import get_current_user

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get("/{company_id}", response_model=CompanyOut)
async def get_company(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Fetch a single Company Record."""
    result = await db.execute(
        select(Company).where(Company.company_id == company_id)
    )
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return CompanyOut.model_validate(company)


@router.get("/{company_id}/contacts", response_model=list[ContactOut])
async def get_company_contacts(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Fetch contacts for a company."""
    result = await db.execute(
        select(Contact).where(Contact.company_id == company_id)
    )
    contacts = result.scalars().all()
    return [ContactOut.model_validate(c) for c in contacts]


@router.get("", response_model=CompanyListOut)
async def list_companies(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    city: str | None = None,
    category_id: uuid.UUID | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List companies with optional filters."""
    query = select(Company)

    if city:
        query = query.where(Company.city.ilike(f"%{city}%"))
    if category_id:
        query = query.where(Company.category_id == category_id)
    if search:
        query = query.where(Company.name.ilike(f"%{search}%"))

    count_q = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_q)
    total = total_result.scalar() or 0

    query = query.order_by(Company.name).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    companies = result.scalars().all()

    return CompanyListOut(
        companies=[CompanyOut.model_validate(c) for c in companies],
        total=total,
        page=page,
        page_size=page_size,
    )
