from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class SequenceStepIn(BaseModel):
    step_order: int
    delay_hours: int = 0
    subject_template: str
    body_template: str
    step_type: str = "email"
    condition: dict | None = None


class CreateCampaignRequest(BaseModel):
    name: str
    lead_ids: list[UUID]
    email_account_id: UUID | None = None
    steps: list[SequenceStepIn]
    settings: dict | None = None


class UpdateCampaignRequest(BaseModel):
    name: str | None = None
    status: str | None = None
    settings: dict | None = None


class CampaignOut(BaseModel):
    campaign_id: UUID
    org_id: UUID
    name: str
    status: str
    created_by: UUID
    email_account_id: UUID | None = None
    recipient_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class CampaignDetailOut(CampaignOut):
    steps: list["SequenceStepOut"] = []
    settings: dict | None = None


class SequenceStepOut(BaseModel):
    step_id: UUID
    step_order: int
    delay_hours: int
    subject_template: str | None = None
    body_template: str | None = None
    step_type: str
    condition: dict | None = None

    model_config = {"from_attributes": True}


class GenerateEmailRequest(BaseModel):
    company_ids: list[UUID]
    template_type: str = "cold"  # cold / follow_up / partnership / marketing
    tone: str = "professional"
    campaign_goal: str | None = None
    custom_instructions: str | None = None


class GeneratedEmail(BaseModel):
    company_id: UUID
    company_name: str
    subject: str
    body: str


class GenerateEmailResponse(BaseModel):
    emails: list[GeneratedEmail]


CampaignDetailOut.model_rebuild()
