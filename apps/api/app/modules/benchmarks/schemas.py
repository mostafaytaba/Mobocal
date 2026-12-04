from datetime import datetime

from pydantic import BaseModel, Field

from app.modules.catalog.schemas import ProductListItem


class TestOut(BaseModel):
    id: int
    slug: str
    name: str
    unit: str | None = None
    higher_is_better: bool
    target_type: str
    score_bucket: str
    source_slug: str
    source_name: str


class RankingItem(BaseModel):
    rank: int
    value: float
    version: str | None = None
    product: ProductListItem


class RankingOut(BaseModel):
    test: TestOut
    category: str | None = None
    items: list[RankingItem] = Field(default_factory=list)


class BenchmarkResultIn(BaseModel):
    test_slug: str
    product_slug: str | None = None
    chip_slug: str | None = None
    value: float
    version: str | None = None
    measured_at: datetime | None = None
    source_url: str | None = None
