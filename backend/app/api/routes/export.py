from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.user import User
from app.schemas.export import ExportRequest
from app.services.export_service import export_companies
from app.utils.deps import get_current_user

router = APIRouter(prefix="/export", tags=["Export"])


@router.post("")
async def trigger_export(
    request: ExportRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Generate XLSX or CSV export of companies/leads."""
    try:
        file_bytes, filename = await export_companies(
            db=db,
            company_ids=request.company_ids,
            search_id=request.search_id,
            lead_ids=request.lead_ids,
            org_id=user.org_id,
            export_format=request.format,
            columns=request.columns,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if request.format == "csv":
        media_type = "text/csv"
    else:
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    return Response(
        content=file_bytes,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
