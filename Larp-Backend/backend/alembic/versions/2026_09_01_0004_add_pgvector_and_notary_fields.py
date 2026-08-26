"""Add pgvector and notary fields.

Revision ID: 0004_add_pgvector_and_notary_fields
Revises: 0003_add_google_auth_and_user_fields
Create Date: 2026-09-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision: str = '0004_add_pgvector_and_notary_fields'
down_revision: Union[str, None] = '0003_add_google_auth_and_user_fields'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable vector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')

    # Create research_source_embeddings table
    op.create_table('research_source_embeddings',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('source_id', sa.UUID(), nullable=False),
        sa.Column('chunk_text', sa.Text(), nullable=False),
        sa.Column('embedding', Vector(1536), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['source_id'], ['research_sources.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_research_source_embeddings_source_id', 'research_source_embeddings', ['source_id'])
    
    # HNSW index for vector column
    op.execute("CREATE INDEX ix_research_source_embeddings_embedding ON research_source_embeddings USING hnsw (embedding vector_l2_ops)")

    # Add notary fields to research_reports
    op.add_column('research_reports', sa.Column('document_hash', sa.String(length=64), nullable=True))
    op.add_column('research_reports', sa.Column('blockchain_tx_id', sa.String(length=100), nullable=True))
    op.add_column('research_reports', sa.Column('is_notarized', sa.Boolean(), server_default=sa.text('false'), nullable=False))


def downgrade() -> None:
    op.drop_column('research_reports', 'is_notarized')
    op.drop_column('research_reports', 'blockchain_tx_id')
    op.drop_column('research_reports', 'document_hash')
    
    op.drop_table('research_source_embeddings')
