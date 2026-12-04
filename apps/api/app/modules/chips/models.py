from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

CHIP_TYPES = ("mobile_soc", "desktop_cpu", "desktop_gpu")


class Chip(Base):
    """SoC موبایل، CPU و GPU کامپیوتر در یک جدول؛ صفحه چیپ از همین ساخته می‌شود."""

    __tablename__ = "chips"
    __table_args__ = (
        CheckConstraint(
            "type IN ('mobile_soc', 'desktop_cpu', 'desktop_gpu')", name="chip_type_valid"
        ),
        Index("ix_chips_specs_gin", "specs", postgresql_using="gin"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    type: Mapped[str] = mapped_column(String(32), nullable=False, default="mobile_soc")
    brand_id: Mapped[int | None] = mapped_column(ForeignKey("brands.id"))
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    slug: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    specs: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    brand: Mapped["Brand | None"] = relationship(lazy="joined")  # noqa: F821
