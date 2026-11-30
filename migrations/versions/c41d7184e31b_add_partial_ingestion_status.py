"""add partial ingestion status

Revision ID: c41d7184e31b
Revises: 060a03c9614f
Create Date: 2026-11-25 19:58:19.338131

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "c41d7184e31b"
down_revision: Union[str, Sequence[str], None] = "060a03c9614f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Allow PARTIAL as an ingestion status."""
    op.drop_constraint("ingestion_status", "rfq_packages", type_="check")
    op.create_check_constraint(
        "ingestion_status",
        "rfq_packages",
        "status IN ('RECEIVED', 'EXTRACTING', 'VALIDATING', "
        "'INGESTED', 'PARTIAL', 'FAILED')",
    )


def downgrade() -> None:
    """Remove PARTIAL; existing PARTIAL packages become FAILED."""
    op.execute("UPDATE rfq_packages SET status = 'FAILED' WHERE status = 'PARTIAL'")
    op.drop_constraint("ingestion_status", "rfq_packages", type_="check")
    op.create_check_constraint(
        "ingestion_status",
        "rfq_packages",
        "status IN ('RECEIVED', 'EXTRACTING', 'VALIDATING', 'INGESTED', 'FAILED')",
    )

