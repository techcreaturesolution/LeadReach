import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.user import User
from app.schemas.lead import AddLeadsRequest, LeadListOut, LeadOut, UpdateLeadRequest
from app.services.lead_service import add_leads, delete_lead, get_leads, update_lead
from app.utils.deps import get_current_user

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.post("", response_model=list[LeadOut])
async def create_leads(
    request: AddLeadsRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Add selected companies to the Lead Database."""
    leads = await add_leads(
        db, user.org_id, request.company_ids, request.owner_user_id
    )
    return [LeadOut.model_validate(l) for l in leads]


@router.get("", response_model=LeadListOut)
async def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    pipeline_stage: str | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Browse/manage all leads."""
    leads, total = await get_leads(
        db, user.org_id,
        page=page, page_size=page_size,
        pipeline_stage=pipeline_stage, search_term=search,
    )
    return LeadListOut(
        leads=[LeadOut.model_validate(l) for l in leads],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.patch("/{lead_id}", response_model=LeadOut)
async def patch_lead(
    lead_id: uuid.UUID,
    request: UpdateLeadRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Update lead pipeline stage or owner."""
    lead = await update_lead(
        db, lead_id, user.org_id,
        pipeline_stage=request.pipeline_stage,
        owner_user_id=request.owner_user_id,
    )
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return LeadOut.model_validate(lead)


@router.delete("/{lead_id}")
async def remove_lead(
    lead_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Remove a lead from the database."""
    deleted = await delete_lead(db, lead_id, user.org_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {"message": "Lead removed"}
