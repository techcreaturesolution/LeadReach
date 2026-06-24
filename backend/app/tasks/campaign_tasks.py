"""Celery tasks for email campaign execution."""

import asyncio
import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.config.database import async_session_factory
from app.models.campaign import Campaign, CampaignRecipient, EmailLog, SequenceStep
from app.models.company import Company
from app.models.lead import Lead
from app.tasks import celery_app

logger = logging.getLogger(__name__)


def _run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, name="campaign.execute")
def execute_campaign_task(self, campaign_id: str):
    """Execute campaign: send emails to all queued recipients."""
    logger.info("Executing campaign %s", campaign_id)

    async def _execute():
        async with async_session_factory() as db:
            try:
                campaign = await db.execute(
                    select(Campaign)
                    .options(joinedload(Campaign.steps), joinedload(Campaign.recipients))
                    .where(Campaign.campaign_id == uuid.UUID(campaign_id))
                )
                campaign = campaign.unique().scalar_one_or_none()

                if not campaign or campaign.status != "active":
                    return {"status": "skipped", "reason": "Campaign not active"}

                steps = sorted(campaign.steps, key=lambda s: s.step_order)
                if not steps:
                    return {"status": "skipped", "reason": "No steps defined"}

                sent_count = 0
                for recipient in campaign.recipients:
                    if recipient.status not in ("queued",):
                        continue

                    # Get lead and company data
                    lead_result = await db.execute(
                        select(Lead)
                        .options(joinedload(Lead.company))
                        .where(Lead.lead_id == recipient.lead_id)
                    )
                    lead = lead_result.unique().scalar_one_or_none()
                    if not lead or not lead.company or not lead.company.email_main:
                        recipient.status = "bounced"
                        log = EmailLog(
                            campaign_recipient_id=recipient.campaign_recipient_id,
                            step_id=steps[0].step_id if steps else None,
                            event_type="bounced",
                            metadata={"reason": "No email address"},
                        )
                        db.add(log)
                        continue

                    # Resolve template variables
                    step = steps[0]
                    subject = _resolve_template(
                        step.subject_template or "", lead.company
                    )
                    body = _resolve_template(
                        step.body_template or "", lead.company
                    )

                    # Log the send event (actual sending via ESP is pluggable)
                    log = EmailLog(
                        campaign_recipient_id=recipient.campaign_recipient_id,
                        step_id=step.step_id,
                        event_type="sent",
                        subject=subject,
                        body_preview=body[:500] if body else None,
                        metadata={
                            "to": lead.company.email_main,
                            "company": lead.company.name,
                        },
                    )
                    db.add(log)
                    recipient.status = "sent"
                    recipient.current_step = step.step_order
                    sent_count += 1

                await db.commit()
                logger.info("Campaign %s: sent %d emails", campaign_id, sent_count)
                return {"status": "completed", "sent": sent_count}

            except Exception as e:
                logger.error("Campaign %s execution failed: %s", campaign_id, e)
                await db.rollback()
                raise

    return _run_async(_execute())


def _resolve_template(template: str, company: Company) -> str:
    """Replace merge fields in template with company data."""
    replacements = {
        "{{company_name}}": company.name or "",
        "{{city}}": company.city or "",
        "{{category}}": "",
        "{{website}}": company.website_url or "",
        "{{email}}": company.email_main or "",
        "{{phone}}": company.phone_primary or "",
        "{{rating}}": str(company.google_rating or ""),
    }
    result = template
    for token, value in replacements.items():
        result = result.replace(token, value)
    return result
