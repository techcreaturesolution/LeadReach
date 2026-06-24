import io
import uuid
from datetime import datetime, timezone

import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company
from app.models.lead import Lead
from app.models.search import SearchResult

EXPORT_COLUMNS = [
    ("name", "Company Name"),
    ("business_type", "Business Type"),
    ("description", "Description"),
    ("address", "Address"),
    ("area", "Area/Locality"),
    ("city", "City"),
    ("state", "State"),
    ("country", "Country"),
    ("pincode", "Pincode"),
    ("phone_primary", "Primary Phone"),
    ("phone_secondary", "Secondary Phone"),
    ("whatsapp", "WhatsApp"),
    ("email_main", "Main Email"),
    ("email_sales", "Sales Email"),
    ("email_support", "Support Email"),
    ("website_url", "Website"),
    ("domain", "Domain"),
    ("linkedin_url", "LinkedIn"),
    ("facebook_url", "Facebook"),
    ("instagram_url", "Instagram"),
    ("x_url", "Twitter/X"),
    ("youtube_url", "YouTube"),
    ("google_rating", "Google Rating"),
    ("google_review_count", "Review Count"),
    ("google_maps_link", "Google Maps"),
    ("business_status", "Status"),
    ("enrichment_status", "Enrichment Status"),
]


async def export_companies(
    db: AsyncSession,
    company_ids: list[uuid.UUID] | None = None,
    search_id: uuid.UUID | None = None,
    lead_ids: list[uuid.UUID] | None = None,
    org_id: uuid.UUID | None = None,
    export_format: str = "xlsx",
    columns: list[str] | None = None,
) -> tuple[bytes, str]:
    """Generate XLSX or CSV export for companies. Returns (file_bytes, filename)."""

    query = select(Company)

    if company_ids:
        query = query.where(Company.company_id.in_(company_ids))
    elif search_id:
        query = (
            query.join(SearchResult, SearchResult.company_id == Company.company_id)
            .where(SearchResult.search_id == search_id)
            .order_by(SearchResult.rank_position)
        )
    elif lead_ids and org_id:
        query = (
            query.join(Lead, Lead.company_id == Company.company_id)
            .where(Lead.lead_id.in_(lead_ids), Lead.org_id == org_id)
        )
    else:
        raise ValueError("Provide company_ids, search_id, or lead_ids")

    result = await db.execute(query)
    companies = list(result.scalars().all())

    if not companies:
        raise ValueError("No companies found for export")

    # Determine columns
    active_columns = columns or [col[0] for col in EXPORT_COLUMNS]
    col_headers = {col[0]: col[1] for col in EXPORT_COLUMNS}

    rows = []
    for c in companies:
        row = {}
        for attr in active_columns:
            header = col_headers.get(attr, attr)
            val = getattr(c, attr, None)
            if isinstance(val, list):
                val = ", ".join(str(v) for v in val)
            row[header] = val
        rows.append(row)

    df = pd.DataFrame(rows)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if export_format == "csv":
        buf = io.StringIO()
        df.to_csv(buf, index=False)
        filename = f"LeadReach_Export_{timestamp}.csv"
        return buf.getvalue().encode("utf-8"), filename

    # XLSX with formatting (SRS XLS-003, XLS-004)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Leads")
        ws = writer.sheets["Leads"]

        # Header styling
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
        alt_fill = PatternFill(start_color="F3F4F6", end_color="F3F4F6", fill_type="solid")

        for col_idx in range(1, len(df.columns) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")

        # Alternating row shading
        for row_idx in range(2, len(df) + 2):
            if row_idx % 2 == 0:
                for col_idx in range(1, len(df.columns) + 1):
                    ws.cell(row=row_idx, column=col_idx).fill = alt_fill

        # Auto-size columns
        for col_idx in range(1, len(df.columns) + 1):
            col_letter = get_column_letter(col_idx)
            max_len = max(
                len(str(ws.cell(row=r, column=col_idx).value or ""))
                for r in range(1, min(len(df) + 2, 100))
            )
            ws.column_dimensions[col_letter].width = min(max_len + 4, 50)

        # Freeze header row
        ws.freeze_panes = "A2"

    filename = f"LeadReach_Export_{timestamp}.xlsx"
    return buf.getvalue(), filename
