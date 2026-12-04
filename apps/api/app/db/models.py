"""نقطه واحد import همه مدل‌ها؛ Alembic و Base.metadata به این فایل تکیه می‌کنند."""

from app.modules.auth.models import AdminUser
from app.modules.benchmarks.models import (
    BenchmarkResult,
    BenchmarkSource,
    BenchmarkTest,
    ImportBatch,
    MatchCandidate,
    RawPage,
    ScrapeRun,
    UnmatchedItem,
)
from app.modules.catalog.models import (
    Brand,
    Category,
    Product,
    ProductAlias,
    ProductExternalId,
    ProductFieldValue,
    ProductVariant,
)
from app.modules.chips.models import Chip
from app.modules.compare.models import ComputedScore

__all__ = [
    "AdminUser",
    "BenchmarkResult",
    "BenchmarkSource",
    "BenchmarkTest",
    "Brand",
    "Category",
    "Chip",
    "ComputedScore",
    "ImportBatch",
    "MatchCandidate",
    "Product",
    "ProductAlias",
    "ProductExternalId",
    "ProductFieldValue",
    "ProductVariant",
    "RawPage",
    "ScrapeRun",
    "UnmatchedItem",
]
