"""add article content embedding

Revision ID: e7a3c9d2b1f4
Revises: c4d2a8e1f9b3
Create Date: 2026-12-12 12:00:00.000000

An embedding of the card's headline + summary, used to skip a story that's
already on the feed under a different URL. Nullable: existing rows are filled
by scripts/backfill_content_embeddings.py.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision: str = 'e7a3c9d2b1f4'
down_revision: Union[str, Sequence[str], None] = 'c4d2a8e1f9b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('articles', sa.Column('content_embedding', Vector(768), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('articles', 'content_embedding')
