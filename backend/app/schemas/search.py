from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class SearchRequest(BaseModel):
    city: str
    category_id: UUID
    sub_category_id: UUID | None = None
    filters: dict | None = None


class SearchOut(BaseModel):
    search_id: UUID
    city: str
    category_id: UUID
    sub_category_id: UUID | None = None
    filters: dict | None = None
    result_count: int
    status: str
    job_id: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SearchJobStatus(BaseModel):
    search_id: UUID
    status: str
    result_count: int
    message: str | None = None
