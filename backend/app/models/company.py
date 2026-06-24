import uuid
from datetime import datetime

from sqlalchemy import (
    String, Text, DateTime, Numeric, Integer, ForeignKey, func, Index,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class Company(Base):
    __tablename__ = "companies"
    __table_args__ = (
        Index("ix_companies_city_category", "city", "category_id"),
        Index("ix_companies_domain", "domain"),
    )

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    # ── Basic Information (SRS 5.1) ───────────────────────
    name: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    category_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("categories.category_id"), nullable=True
    )
    sub_category_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("categories.category_id"), nullable=True
    )
    business_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # ── Location (SRS 5.2) ────────────────────────────────
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    area: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    state: Mapped[str | None] = mapped_column(String(255), nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), default="India")
    pincode: Mapped[str | None] = mapped_column(String(20), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Numeric(10, 7), nullable=True)
    longitude: Mapped[float | None] = mapped_column(Numeric(10, 7), nullable=True)

    # ── Contact Information (SRS 5.3) ─────────────────────
    phone_primary: Mapped[str | None] = mapped_column(String(30), nullable=True)
    phone_secondary: Mapped[str | None] = mapped_column(String(30), nullable=True)
    whatsapp: Mapped[str | None] = mapped_column(String(30), nullable=True)

    # ── Email Information (SRS 5.4) ───────────────────────
    email_main: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email_sales: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email_support: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # ── Website Information (SRS 5.5) ─────────────────────
    website_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    domain: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # ── Social Media (SRS 5.6) ────────────────────────────
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    facebook_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    instagram_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    x_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    youtube_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # ── Google Business Information (SRS 5.7) ─────────────
    google_rating: Mapped[float | None] = mapped_column(Numeric(3, 2), nullable=True)
    google_review_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    google_maps_link: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # ── Additional (SRS 5.8) ──────────────────────────────
    business_status: Mapped[str] = mapped_column(String(50), default="active")
    opening_hours: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    services: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    products: Mapped[list | None] = mapped_column(JSONB, nullable=True)

    # ── Enrichment Metadata ───────────────────────────────
    enrichment_status: Mapped[str] = mapped_column(String(50), default="pending")
    field_sources: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    last_enriched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    category = relationship("Category", back_populates="companies", foreign_keys=[category_id])
    sub_category = relationship("Category", foreign_keys=[sub_category_id])
    contacts = relationship("Contact", back_populates="company", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="company")
    search_results = relationship("SearchResult", back_populates="company")
