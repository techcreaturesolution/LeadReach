import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.company import Company
from app.models.lead import Lead


async def add_leads(
    db: AsyncSession,
    org_id: uuid.UUID,
    company_ids: list[uuid.UUID],
    owner_user_id: uuid.UUID | None = None,
) -> list[Lead]:
    leads = []
    for cid in company_ids:
        # Skip if already exists
        existing = await db.execute(
            select(Lead).where(Lead.org_id == org_id, Lead.company_id == cid)
        )
        if existing.scalar_one_or_none():
            continue
        lead = Lead(org_id=org_id, company_id=cid, owner_user_id=owner_user_id)
        db.add(lead)
        leads.append(lead)
    await db.flush()
    return leads


async def get_leads(
    db: AsyncSession,
    org_id: uuid.UUID,
    page: int = 1,
    page_size: int = 25,
    pipeline_stage: str | None = None,
    search_term: str | None = None,
) -> tuple[list[Lead], int]:
    base_query = (
        select(Lead)
        .options(joinedload(Lead.company))
        .where(Lead.org_id == org_id)
    )

    if pipeline_stage:
        base_query = base_query.where(Lead.pipeline_stage == pipeline_stage)

    if search_term:
        base_query = base_query.join(Company).where(
            Company.name.ilike(f"%{search_term}%")
        )

    count_query = select(func.count()).select_from(
        select(Lead.lead_id).where(Lead.org_id == org_id).subquery()
    )
    if pipeline_stage:
        count_query = select(func.count()).select_from(
            select(Lead.lead_id)
            .where(Lead.org_id == org_id, Lead.pipeline_stage == pipeline_stage)
            .subquery()
        )
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    base_query = base_query.order_by(Lead.added_at.desc())
    offset = (page - 1) * page_size
    base_query = base_query.offset(offset).limit(page_size)

    result = await db.execute(base_query)
    leads = list(result.unique().scalars().all())
    return leads, total


async def update_lead(
    db: AsyncSession,
    lead_id: uuid.UUID,
    org_id: uuid.UUID,
    pipeline_stage: str | None = None,
    owner_user_id: uuid.UUID | None = None,
) -> Lead | None:
    result = await db.execute(
        select(Lead).where(Lead.lead_id == lead_id, Lead.org_id == org_id)
    )
    lead = result.scalar_one_or_none()
    if not lead:
        return None
    if pipeline_stage is not None:
        lead.pipeline_stage = pipeline_stage
    if owner_user_id is not None:
        lead.owner_user_id = owner_user_id
    await db.flush()
    return lead


async def delete_lead(db: AsyncSession, lead_id: uuid.UUID, org_id: uuid.UUID) -> bool:
    result = await db.execute(
        select(Lead).where(Lead.lead_id == lead_id, Lead.org_id == org_id)
    )
    lead = result.scalar_one_or_none()
    if not lead:
        return False
    await db.delete(lead)
    await db.flush()
    return True
