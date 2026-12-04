from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.modules.catalog.schemas import BrandBrief, ProductListItem


class ChipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    type: str
    brand: BrandBrief | None = None
    specs: dict[str, Any] = Field(default_factory=dict)


class ChipDetailOut(ChipOut):
    products: list[ProductListItem] = Field(default_factory=list)
