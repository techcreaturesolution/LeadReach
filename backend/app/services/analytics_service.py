import uuid

from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.campaign import Campaign, CampaignRecipient, EmailLog
from app.models.company import Company
from app.models.lead import Lead
from app.models.search import Search
from app.schemas.analytics import AnalyticsSummary


async def get_analytics_summary(
    db: AsyncSession, org_id: uuid.UUID
) -> AnalyticsSummary:
    # Discovery metrics
    search_count = await db.execute(
        select(func.count()).select_from(Search).where(Search.org_id == org_id)
    )

    company_stats = await db.execute(
        select(
            func.count(Company.company_id),
            func.sum(case((Company.enrichment_status == "complete", 1), else_=0)),
            func.sum(case((Company.enrichment_status == "partial", 1), else_=0)),
            func.sum(case((Company.email_main.isnot(None), 1), else_=0)),
            func.sum(case((Company.phone_primary.isnot(None), 1), else_=0)),
            func.sum(case((Company.website_url.isnot(None), 1), else_=0)),
            func.sum(
                case(
                    (
                        (Company.linkedin_url.isnot(None))
                        | (Company.facebook_url.isnot(None))
                        | (Company.instagram_url.isnot(None)),
                        1,
                    ),
                    else_=0,
                )
            ),
        )
    )
    company_row = company_stats.one()

    # Lead metrics
    lead_stats = await db.execute(
        select(
            func.count(Lead.lead_id),
            func.sum(case((Lead.pipeline_stage == "new", 1), else_=0)),
            func.sum(case((Lead.pipeline_stage == "contacted", 1), else_=0)),
            func.sum(case((Lead.pipeline_stage == "replied", 1), else_=0)),
            func.sum(case((Lead.pipeline_stage == "qualified", 1), else_=0)),
            func.sum(case((Lead.pipeline_stage == "won", 1), else_=0)),
            func.sum(case((Lead.pipeline_stage == "lost", 1), else_=0)),
        ).where(Lead.org_id == org_id)
    )
    lead_row = lead_stats.one()

    # Campaign metrics
    campaign_count = await db.execute(
        select(func.count()).select_from(Campaign).where(Campaign.org_id == org_id)
    )
    active_campaigns = await db.execute(
        select(func.count())
        .select_from(Campaign)
        .where(Campaign.org_id == org_id, Campaign.status == "active")
    )

    # Email metrics
    email_stats = await db.execute(
        select(EmailLog.event_type, func.count())
        .join(CampaignRecipient)
        .join(Campaign)
        .where(Campaign.org_id == org_id)
        .group_by(EmailLog.event_type)
    )
    email_counts = {row[0]: row[1] for row in email_stats.all()}

    return AnalyticsSummary(
        total_searches=search_count.scalar() or 0,
        total_companies_discovered=company_row[0] or 0,
        enrichment_complete=int(company_row[1] or 0),
        enrichment_partial=int(company_row[2] or 0),
        companies_with_email=int(company_row[3] or 0),
        companies_with_phone=int(company_row[4] or 0),
        companies_with_website=int(company_row[5] or 0),
        companies_with_social=int(company_row[6] or 0),
        total_campaigns=campaign_count.scalar() or 0,
        active_campaigns=active_campaigns.scalar() or 0,
        emails_sent=email_counts.get("sent", 0),
        emails_delivered=email_counts.get("delivered", 0),
        emails_opened=email_counts.get("opened", 0),
        emails_clicked=email_counts.get("clicked", 0),
        emails_replied=email_counts.get("replied", 0),
        emails_bounced=email_counts.get("bounced", 0),
        emails_unsubscribed=email_counts.get("unsubscribed", 0),
        total_leads=lead_row[0] or 0,
        leads_new=int(lead_row[1] or 0),
        leads_contacted=int(lead_row[2] or 0),
        leads_replied=int(lead_row[3] or 0),
        leads_qualified=int(lead_row[4] or 0),
        leads_won=int(lead_row[5] or 0),
        leads_lost=int(lead_row[6] or 0),
    )
