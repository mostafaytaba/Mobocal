from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CategoryBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name_fa: str
    name_en: str


class CategoryOut(CategoryBrief):
    spec_schema: dict[str, Any] = Field(default_factory=dict)


class BrandBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    logo_url: str | None = None


class ChipBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    type: str


class VariantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ram_gb: int | None = None
    storage_gb: int | None = None
    model_code: str | None = None
    region: str | None = None


class ProductListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    brand: BrandBrief
    category: CategoryBrief
    chip: ChipBrief | None = None
    release_date: date | None = None
    status: str
    image_url: str | None = None
    completeness: float = 0.0
    score: float | None = None
    specs: dict[str, Any] = Field(default_factory=dict)


class ProductDetail(ProductListItem):
    data_status: str
    canonical_key: str
    variants: list[VariantOut] = Field(default_factory=list)
    updated_at: datetime | None = None


class ProductListOut(BaseModel):
    items: list[ProductListItem]
    next_cursor: str | None = None
    has_more: bool = False


class BenchmarkRow(BaseModel):
    test_slug: str
    test_name: str
    source_slug: str
    source_name: str
    unit: str | None = None
    higher_is_better: bool = True
    score_bucket: str = "performance"
    version: str | None = None
    value: float
    source_url: str | None = None
    measured_at: datetime | None = None


class ProductBenchmarksOut(BaseModel):
    product: ProductListItem
    results: list[BenchmarkRow]


class ProductCreate(BaseModel):
    category_slug: str
    brand_slug: str
    name: str
    slug: str | None = None
    release_date: date | None = None
    status: str = "available"
    data_status: str = "unverified"
    chip_slug: str | None = None
    image_url: str | None = None
    specs: dict[str, Any] = Field(default_factory=dict)
    variants: list[VariantOut] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    name: str | None = None
    release_date: date | None = None
    status: str | None = None
    data_status: str | None = None
    chip_slug: str | None = None
    image_url: str | None = None
    specs: dict[str, Any] | None = None
