"""add fts gin and pgvector hnsw indexes

Revision ID: a9c4e120f3b1
Revises: 6b5e7401ea9b
"""
from alembic import op

revision = "a9c4e120f3b1"
down_revision = "6b5e7401ea9b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "ix_principles_search_vector",
        "principles",
        ["search_vector"],
        unique=False,
        postgresql_using="gin",
    )
    op.create_index(
        "ix_principles_embedding",
        "principles",
        ["embedding"],
        unique=False,
        postgresql_using="hnsw",
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )


def downgrade() -> None:
    op.drop_index("ix_principles_embedding", table_name="principles")
    op.drop_index("ix_principles_search_vector", table_name="principles")
