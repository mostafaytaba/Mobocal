from pydantic import BaseModel, Field

from app.modules.catalog.schemas import ProductListItem


class SearchOut(BaseModel):
    query: str
    items: list[ProductListItem] = Field(default_factory=list)
