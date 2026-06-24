from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.category import Category
from app.schemas.category import CategoryOut

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryOut])
async def list_categories(db: AsyncSession = Depends(get_db)):
    """List all top-level categories with their subcategories."""
    result = await db.execute(
        select(Category).where(Category.parent_category_id.is_(None)).order_by(Category.name)
    )
    categories = result.scalars().all()

    output = []
    for cat in categories:
        sub_result = await db.execute(
            select(Category).where(Category.parent_category_id == cat.category_id).order_by(Category.name)
        )
        subs = sub_result.scalars().all()
        cat_out = CategoryOut(
            category_id=cat.category_id,
            name=cat.name,
            slug=cat.slug,
            icon=cat.icon,
            subcategories=[
                CategoryOut(
                    category_id=s.category_id,
                    name=s.name,
                    slug=s.slug,
                    icon=s.icon,
                    parent_category_id=s.parent_category_id,
                )
                for s in subs
            ],
        )
        output.append(cat_out)
    return output
