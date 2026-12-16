"""SQLAlchemy models. Schema changes go through Alembic migrations."""
from datetime import date

from pgvector.sqlalchemy import Vector
from sqlalchemy import ARRAY, Date, Index, String, Text
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

EMBEDDING_DIM = 384  # TODO(phase-2): match the chosen embedding model.


class Base(DeclarativeBase):
    pass


class PrincipleRecord(Base):
    __tablename__ = "principles"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    source_title: Mapped[str] = mapped_column(String)
    url: Mapped[str] = mapped_column(String)
    section: Mapped[str] = mapped_column(String, default="")
    principle_text: Mapped[str] = mapped_column(Text)
    principle_type: Mapped[str] = mapped_column(String)
    applies_when: Mapped[str] = mapped_column(Text, default="")
    exceptions: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    source_family: Mapped[str] = mapped_column(String)
    version: Mapped[str] = mapped_column(String, default="")
    checked_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    hash: Mapped[str] = mapped_column(String)
    review_status: Mapped[str] = mapped_column(String, default="auto")
    group_id: Mapped[str | None] = mapped_column(String, nullable=True)
    search_vector: Mapped[str | None] = mapped_column(TSVECTOR, nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_DIM), nullable=True)

    __table_args__ = (
        Index("ix_principles_search_vector", "search_vector", postgresql_using="gin"),
        Index(
            "ix_principles_embedding",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )
