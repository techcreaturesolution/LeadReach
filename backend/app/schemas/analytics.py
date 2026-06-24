from pydantic import BaseModel


class AnalyticsSummary(BaseModel):
    # Discovery metrics
    total_searches: int = 0
    total_companies_discovered: int = 0
    enrichment_complete: int = 0
    enrichment_partial: int = 0
    companies_with_email: int = 0
    companies_with_phone: int = 0
    companies_with_website: int = 0
    companies_with_social: int = 0

    # Outreach metrics
    total_campaigns: int = 0
    active_campaigns: int = 0
    emails_sent: int = 0
    emails_delivered: int = 0
    emails_opened: int = 0
    emails_clicked: int = 0
    emails_replied: int = 0
    emails_bounced: int = 0
    emails_unsubscribed: int = 0

    # Lead metrics
    total_leads: int = 0
    leads_new: int = 0
    leads_contacted: int = 0
    leads_replied: int = 0
    leads_qualified: int = 0
    leads_won: int = 0
    leads_lost: int = 0


class CampaignAnalytics(BaseModel):
    campaign_id: str
    campaign_name: str
    sent: int = 0
    delivered: int = 0
    opened: int = 0
    clicked: int = 0
    replied: int = 0
    bounced: int = 0
    unsubscribed: int = 0
    open_rate: float = 0.0
    click_rate: float = 0.0
    reply_rate: float = 0.0
