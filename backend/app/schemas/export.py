from uuid import UUID

from pydantic import BaseModel


class ExportRequest(BaseModel):
    search_id: UUID | None = None
    lead_ids: list[UUID] | None = None
    company_ids: list[UUID] | None = None
    format: str = "xlsx"  # xlsx / csv
    columns: list[str] | None = None  # None = all columns


class ExportJobOut(BaseModel):
    job_id: str
    status: str
    download_url: str | None = None
    filename: str | None = None
