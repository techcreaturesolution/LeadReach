import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.campaign import (
    Campaign,
    CampaignRecipient,
    EmailLog,
    SequenceStep,
)
from app.models.lead import Lead
from app.schemas.campaign import CreateCampaignRequest, SequenceStepIn


async def create_campaign(
    db: AsyncSession,
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    request: CreateCampaignRequest,
) -> Campaign:
    campaign = Campaign(
        org_id=org_id,
        name=request.name,
        created_by=user_id,
        email_account_id=request.email_account_id,
        settings=request.settings,
        status="draft",
    )
    db.add(campaign)
    await db.flush()

    # Add sequence steps
    for step_in in request.steps:
        step = SequenceStep(
            campaign_id=campaign.campaign_id,
            step_order=step_in.step_order,
            delay_hours=step_in.delay_hours,
            subject_template=step_in.subject_template,
            body_template=step_in.body_template,
            step_type=step_in.step_type,
            condition=step_in.condition,
        )
        db.add(step)

    # Add recipients
    for lead_id in request.lead_ids:
        recipient = CampaignRecipient(
            campaign_id=campaign.campaign_id,
            lead_id=lead_id,
            status="queued",
        )
        db.add(recipient)

    await db.flush()
    return campaign


async def get_campaigns(
    db: AsyncSession,
    org_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
    status: str | None = None,
) -> tuple[list[Campaign], int]:
    base_query = select(Campaign).where(Campaign.org_id == org_id)
    if status:
        base_query = base_query.where(Campaign.status == status)

    count_result = await db.execute(
        select(func.count()).select_from(base_query.subquery())
    )
    total = count_result.scalar() or 0

    result = await db.execute(
        base_query.order_by(Campaign.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    campaigns = list(result.scalars().all())

    # Attach recipient count
    for c in campaigns:
        count_res = await db.execute(
            select(func.count())
            .select_from(CampaignRecipient)
            .where(CampaignRecipient.campaign_id == c.campaign_id)
        )
        c.recipient_count = count_res.scalar() or 0

    return campaigns, total


async def get_campaign_detail(
    db: AsyncSession, campaign_id: uuid.UUID, org_id: uuid.UUID
) -> Campaign | None:
    result = await db.execute(
        select(Campaign)
        .options(joinedload(Campaign.steps), joinedload(Campaign.recipients))
        .where(Campaign.campaign_id == campaign_id, Campaign.org_id == org_id)
    )
    return result.unique().scalar_one_or_none()


async def update_campaign_status(
    db: AsyncSession, campaign_id: uuid.UUID, org_id: uuid.UUID, status: str
) -> Campaign | None:
    result = await db.execute(
        select(Campaign).where(
            Campaign.campaign_id == campaign_id, Campaign.org_id == org_id
        )
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        return None
    campaign.status = status
    await db.flush()
    return campaign


async def get_campaign_analytics(
    db: AsyncSession, campaign_id: uuid.UUID
) -> dict:
    """Aggregate email event counts for a campaign."""
    result = await db.execute(
        select(EmailLog.event_type, func.count())
        .join(CampaignRecipient)
        .where(CampaignRecipient.campaign_id == campaign_id)
        .group_by(EmailLog.event_type)
    )
    counts = {row[0]: row[1] for row in result.all()}
    sent = counts.get("sent", 0)
    return {
        "sent": sent,
        "delivered": counts.get("delivered", 0),
        "opened": counts.get("opened", 0),
        "clicked": counts.get("clicked", 0),
        "replied": counts.get("replied", 0),
        "bounced": counts.get("bounced", 0),
        "unsubscribed": counts.get("unsubscribed", 0),
        "open_rate": round(counts.get("opened", 0) / sent * 100, 2) if sent else 0,
        "click_rate": round(counts.get("clicked", 0) / sent * 100, 2) if sent else 0,
        "reply_rate": round(counts.get("replied", 0) / sent * 100, 2) if sent else 0,
    }
