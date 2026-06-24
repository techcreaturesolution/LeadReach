from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.schemas.company import CompanyOut


class AddLeadsRequest(BaseModel):
    company_ids: list[UUID]
    owner_user_id: UUID | None = None


class UpdateLeadRequest(BaseModel):
    pipeline_stage: str | None = None
    owner_user_id: UUID | None = None


class LeadOut(BaseModel):
    lead_id: UUID
    org_id: UUID
    company_id: UUID
    pipeline_stage: str
    owner_user_id: UUID | None = None
    added_at: datetime
    company: CompanyOut | None = None

    model_config = {"from_attributes": True}


class LeadListOut(BaseModel):
    leads: list[LeadOut]
    total: int
    page: int
    page_size: int
