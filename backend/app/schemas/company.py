from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CompanyOut(BaseModel):
    company_id: UUID
    name: str
    category_id: UUID | None = None
    sub_category_id: UUID | None = None
    business_type: str | None = None
    description: str | None = None

    # Location
    address: str | None = None
    area: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    pincode: str | None = None
    latitude: float | None = None
    longitude: float | None = None

    # Contact
    phone_primary: str | None = None
    phone_secondary: str | None = None
    whatsapp: str | None = None

    # Email
    email_main: str | None = None
    email_sales: str | None = None
    email_support: str | None = None

    # Website
    website_url: str | None = None
    domain: str | None = None

    # Social
    linkedin_url: str | None = None
    facebook_url: str | None = None
    instagram_url: str | None = None
    x_url: str | None = None
    youtube_url: str | None = None

    # Google
    google_rating: float | None = None
    google_review_count: int | None = None
    google_maps_link: str | None = None

    # Additional
    business_status: str = "active"
    opening_hours: dict | None = None
    services: list | None = None
    products: list | None = None

    # Enrichment
    enrichment_status: str = "pending"
    last_enriched_at: datetime | None = None

    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class CompanyListOut(BaseModel):
    companies: list[CompanyOut]
    total: int
    page: int
    page_size: int


class ContactOut(BaseModel):
    contact_id: UUID
    company_id: UUID
    first_name: str | None = None
    last_name: str | None = None
    role_title: str | None = None
    email: str | None = None
    phone: str | None = None

    model_config = {"from_attributes": True}
