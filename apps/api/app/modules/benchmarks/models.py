from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

SCORE_BUCKETS = ("performance", "camera", "battery", "display", "other")


class BenchmarkSource(Base):
    """منبع بنچمارک: geekbench, antutu, dxomark, mobokal_battery, gsmarena ..."""

    __tablename__ = "benchmark_sources"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    kind: Mapped[str] = mapped_column(String(32), nullable=False, default="benchmark")
    license_note: Mapped[str | None] = mapped_column(Text)
    website: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class BenchmarkTest(Base):
    """تعریف هر تست؛ هر بنچمارک جدید فقط یک ردیف اینجاست، نه کد جدید."""

    __tablename__ = "benchmark_tests"
    __table_args__ = (
        CheckConstraint(
            "target_type IN ('product', 'chip')", name="benchmark_test_target_valid"
        ),
        CheckConstraint(
            "score_bucket IN ('performance', 'camera', 'battery', 'display', 'other')",
            name="benchmark_test_bucket_valid",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("benchmark_sources.id"), nullable=False)
    slug: Mapped[str] = mapped_column(String(96), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    unit: Mapped[str | None] = mapped_column(String(32))
    higher_is_better: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    target_type: Mapped[str] = mapped_column(String(16), nullable=False, default="product")
    score_bucket: Mapped[str] = mapped_column(String(16), nullable=False, default="performance")

    source: Mapped[BenchmarkSource] = relationship(lazy="joined")


class BenchmarkResult(Base):
    """نتیجه خام؛ UNIQUE با NULLS NOT DISTINCT تا Upsert درست کار کند."""

    __tablename__ = "benchmark_results"
    __table_args__ = (
        UniqueConstraint(
            "test_id",
            "product_id",
            "chip_id",
            "version",
            name="uq_result",
            postgresql_nulls_not_distinct=True,
        ),
        CheckConstraint(
            "(product_id IS NOT NULL) <> (chip_id IS NOT NULL)", name="result_single_target"
        ),
        Index("ix_benchmark_results_test_value", "test_id", "value"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    test_id: Mapped[int] = mapped_column(ForeignKey("benchmark_tests.id"), nullable=False)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    chip_id: Mapped[int | None] = mapped_column(ForeignKey("chips.id", ondelete="CASCADE"))
    value: Mapped[Decimal] = mapped_column(Numeric(14, 3), nullable=False)
    version: Mapped[str | None] = mapped_column(String(48))
    measured_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source_url: Mapped[str | None] = mapped_column(Text)
    raw: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    test: Mapped[BenchmarkTest] = relationship(lazy="joined")


class ScrapeRun(Base):
    __tablename__ = "scrape_runs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("benchmark_sources.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="queued")
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    pages: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ok: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error: Mapped[str | None] = mapped_column(Text)


class RawPage(Base):
    """HTML خام هر صفحه؛ با تغییر ساختار منبع، پارسر روی همین داده دوباره اجرا می‌شود."""

    __tablename__ = "raw_pages"
    __table_args__ = (UniqueConstraint("source_id", "url", "html_hash", name="uq_raw_page"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("benchmark_sources.id"), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    html_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    path: Mapped[str | None] = mapped_column(Text)


class ImportBatch(Base):
    __tablename__ = "import_batches"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    file_name: Mapped[str | None] = mapped_column(Text)
    rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MatchCandidate(Base):
    """تطبیق مشکوک (۸۰ تا ۹۳) که ادمین باید تایید کند."""

    __tablename__ = "match_candidates"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("benchmark_sources.id"), nullable=False)
    raw_name: Mapped[str] = mapped_column(Text, nullable=False)
    candidate_product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class UnmatchedItem(Base):
    """دستگاه ناشناخته؛ اسکرپر هرگز خودش محصول نمی‌سازد."""

    __tablename__ = "unmatched_items"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("benchmark_sources.id"), nullable=False)
    raw_name: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
