import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.config.database import get_db
from app.models.company import Company
from app.models.user import User
from app.schemas.campaign import (
    CampaignDetailOut,
    CampaignOut,
    CreateCampaignRequest,
    GenerateEmailRequest,
    GenerateEmailResponse,
    GeneratedEmail,
    SequenceStepOut,
    UpdateCampaignRequest,
)
from app.services.campaign_service import (
    create_campaign,
    get_campaign_analytics,
    get_campaign_detail,
    get_campaigns,
    update_campaign_status,
)
from app.agents.email_writer_agent import generate_emails_batch
from app.tasks.campaign_tasks import execute_campaign_task
from app.utils.deps import get_current_user

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.post("", response_model=CampaignOut)
async def create_new_campaign(
    request: CreateCampaignRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Create a campaign from selected leads."""
    campaign = await create_campaign(db, user.org_id, user.user_id, request)
    campaign.recipient_count = len(request.lead_ids)
    return CampaignOut.model_validate(campaign)


@router.get("", response_model=dict)
async def list_campaigns(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List all campaigns for the organization."""
    campaigns, total = await get_campaigns(
        db, user.org_id, page=page, page_size=page_size, status=status
    )
    return {
        "campaigns": [CampaignOut.model_validate(c) for c in campaigns],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{campaign_id}", response_model=CampaignDetailOut)
async def get_campaign(
    campaign_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Get campaign details with steps."""
    campaign = await get_campaign_detail(db, campaign_id, user.org_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    return CampaignDetailOut(
        campaign_id=campaign.campaign_id,
        org_id=campaign.org_id,
        name=campaign.name,
        status=campaign.status,
        created_by=campaign.created_by,
        email_account_id=campaign.email_account_id,
        recipient_count=len(campaign.recipients),
        created_at=campaign.created_at,
        steps=[SequenceStepOut.model_validate(s) for s in campaign.steps],
        settings=campaign.settings,
    )


@router.post("/{campaign_id}/send")
async def send_campaign(
    campaign_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Activate sending for a campaign."""
    campaign = await update_campaign_status(db, campaign_id, user.org_id, "active")
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    await db.commit()

    # Dispatch background task
    task = execute_campaign_task.delay(str(campaign_id))
    return {"message": "Campaign sending started", "task_id": task.id}


@router.patch("/{campaign_id}", response_model=CampaignOut)
async def update_campaign(
    campaign_id: uuid.UUID,
    request: UpdateCampaignRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Update campaign (pause, resume, edit)."""
    if request.status:
        campaign = await update_campaign_status(db, campaign_id, user.org_id, request.status)
    else:
        campaign = await get_campaign_detail(db, campaign_id, user.org_id)

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    if request.name:
        campaign.name = request.name
    if request.settings:
        campaign.settings = request.settings
    await db.flush()

    return CampaignOut.model_validate(campaign)


@router.get("/{campaign_id}/analytics")
async def campaign_analytics(
    campaign_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Get analytics for a specific campaign."""
    return await get_campaign_analytics(db, campaign_id)


@router.post("/email/generate", response_model=GenerateEmailResponse)
async def generate_emails(
    request: GenerateEmailRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Invoke AI Email Writer Agent to generate personalized drafts."""
    # Fetch company data
    companies_data = []
    for cid in request.company_ids:
        result = await db.execute(
            select(Company).where(Company.company_id == cid)
        )
        company = result.scalar_one_or_none()
        if company:
            companies_data.append({
                "company_id": str(company.company_id),
                "name": company.name,
                "category": "",
                "city": company.city,
                "services": company.services or [],
                "website_url": company.website_url,
                "email_main": company.email_main,
            })

    if not companies_data:
        raise HTTPException(status_code=400, detail="No valid companies found")

    results = await generate_emails_batch(
        companies_data,
        template_type=request.template_type,
        tone=request.tone,
        campaign_goal=request.campaign_goal,
        custom_instructions=request.custom_instructions,
    )

    return GenerateEmailResponse(
        emails=[GeneratedEmail(**r) for r in results if not r.get("error")]
    )
