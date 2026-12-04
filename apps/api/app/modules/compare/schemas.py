from pydantic import BaseModel, Field

from app.modules.catalog.schemas import ProductListItem


class CompareCell(BaseModel):
    product_id: int
    value: float | None = None
    normalized: float | None = None
    is_winner: bool = False
    version: str | None = None


class CompareRow(BaseModel):
    test_slug: str
    test_name: str
    source_slug: str
    source_name: str
    unit: str | None = None
    higher_is_better: bool = True
    score_bucket: str = "performance"
    best_value: float | None = None
    cells: list[CompareCell] = Field(default_factory=list)


class ComparedProduct(BaseModel):
    product: ProductListItem
    overall_score: float | None = None
    stored_score: float | None = None
    buckets: dict[str, float] = Field(default_factory=dict)


class CompareOut(BaseModel):
    products: list[ComparedProduct]
    rows: list[CompareRow]
    weights: dict[str, float]
    cached: bool = False
