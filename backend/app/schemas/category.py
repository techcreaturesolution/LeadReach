from uuid import UUID

from pydantic import BaseModel


class CategoryOut(BaseModel):
    category_id: UUID
    name: str
    slug: str
    icon: str | None = None
    parent_category_id: UUID | None = None
    subcategories: list["CategoryOut"] = []

    model_config = {"from_attributes": True}


CategoryOut.model_rebuild()
