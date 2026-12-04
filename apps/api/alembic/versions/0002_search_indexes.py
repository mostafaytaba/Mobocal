"""search indexes (pg_trgm)

Revision ID: 0002_search_indexes
Revises: 7a095f8b6e19
"""
from alembic import op

revision = "0002_search_indexes"
down_revision = "7a095f8b6e19"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_products_name_trgm "
        "ON products USING gin (name gin_trgm_ops)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_products_name_trgm")
