from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.modules.compare.models import ComputedScore


class Category(Base):
    """دسته‌ها: phone, tablet, desktop_cpu, desktop_gpu, laptop ...

    spec_schema یک JSON Schema است که فرم ادمین و اعتبارسنجی از روی آن ساخته می‌شود.
    """

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name_fa: Mapped[str] = mapped_column(String(128), nullable=False)
    name_en: Mapped[str] = mapped_column(String(128), nullable=False)
    spec_schema: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    products: Mapped[list["Product"]] = relationship(back_populates="category")


class Brand(Base):
    __tablename__ = "brands"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    logo_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    products: Mapped[list["Product"]] = relationship(back_populates="brand")


class Product(Base):
    """هر دستگاه یا قطعه؛ مشخصات متغیر در specs (JSONB) نگه داشته می‌شود."""

    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("category_id", "brand_id", "slug", name="uq_product"),
        UniqueConstraint("canonical_key", name="uq_products_canonical_key"),
        Index("ix_products_specs_gin", "specs", postgresql_using="gin"),
        Index("ix_products_category_status", "category_id", "status"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"), nullable=False)
    slug: Mapped[str] = mapped_column(String(160), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    canonical_key: Mapped[str] = mapped_column(String(220), nullable=False)
    release_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="available")
    data_status: Mapped[str] = mapped_column(String(32), nullable=False, default="unverified")
    specs: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    chip_id: Mapped[int | None] = mapped_column(ForeignKey("chips.id"))
    image_url: Mapped[str | None] = mapped_column(Text)
    completeness: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    category: Mapped[Category] = relationship(back_populates="products", lazy="joined")
    brand: Mapped[Brand] = relationship(back_populates="products", lazy="joined")
    chip: Mapped["Chip | None"] = relationship(lazy="joined")  # noqa: F821
    variants: Mapped[list["ProductVariant"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    computed_score: Mapped["ComputedScore | None"] = relationship(
        uselist=False, lazy="joined", viewonly=True
    )

    @property
    def score(self) -> float | None:
        """امتیاز کلی موبوکال؛ از جدول computed_scores خوانده می‌شود."""
        return self.computed_score.score if self.computed_score is not None else None


class ProductVariant(Base):
    """نسخه‌های رم/حافظه/منطقه؛ چیپ می‌تواند بین نسخه‌ها فرق کند (Exynos/Snapdragon)."""

    __tablename__ = "product_variants"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    ram_gb: Mapped[int | None] = mapped_column(Integer)
    storage_gb: Mapped[int | None] = mapped_column(Integer)
    model_code: Mapped[str | None] = mapped_column(String(64))
    region: Mapped[str | None] = mapped_column(String(32))
    chip_id: Mapped[int | None] = mapped_column(ForeignKey("chips.id"))

    product: Mapped[Product] = relationship(back_populates="variants")


class ProductExternalId(Base):
    """شناسه دستگاه در منابع بیرونی (GSMArena و ...)؛ پل اتصال بنچمارک‌ها."""

    __tablename__ = "product_external_ids"

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), primary_key=True
    )
    source: Mapped[str] = mapped_column(String(64), primary_key=True)
    external_id: Mapped[str] = mapped_column(String(160), primary_key=True)
    url: Mapped[str | None] = mapped_column(Text)


class ProductAlias(Base):
    """نام‌های مستعار نرمال‌شده هر منبع؛ هر اسم مستعار فقط به یک محصول اشاره می‌کند."""

    __tablename__ = "product_aliases"
    __table_args__ = (UniqueConstraint("source_id", "alias_norm", name="uq_product_alias"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    source_id: Mapped[int] = mapped_column(ForeignKey("benchmark_sources.id"), nullable=False)
    alias_norm: Mapped[str] = mapped_column(Text, nullable=False)


class ProductFieldValue(Base):
    """هر مقدار مشخصات با منبع و اطمینان خودش؛ Resolver مقدار نهایی را می‌سازد."""

    __tablename__ = "product_field_values"

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), primary_key=True
    )
    field_key: Mapped[str] = mapped_column(String(120), primary_key=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("benchmark_sources.id"), primary_key=True
    )
    value: Mapped[Any] = mapped_column(JSONB, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    is_locked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
