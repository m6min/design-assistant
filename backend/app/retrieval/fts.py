"""Phase 2: PostgreSQL full-text search using the `english` text search config."""
from sqlalchemy import func, select

from app.core.db import SessionLocal
from app.models.principle import PrincipleRecord
from app.schemas.principle import Principle, RetrievedPrinciple


def _to_principle(row: PrincipleRecord) -> Principle:
    return Principle.model_validate(row, from_attributes=True)


class FTSRetriever:
    def search(self, topics: list[str], limit: int = 10) -> list[RetrievedPrinciple]:
        query_text = " OR ".join(t.strip() for t in topics if t.strip())
        if not query_text:
            return []

        ts_query = func.websearch_to_tsquery("english", query_text)
        rank = func.ts_rank(PrincipleRecord.search_vector, ts_query)

        stmt = (
            select(PrincipleRecord, rank.label("score"))
            .where(PrincipleRecord.search_vector.op("@@")(ts_query))
            .order_by(rank.desc())
            .limit(limit)
        )

        with SessionLocal() as db:
            rows = db.execute(stmt).all()

        return [
            RetrievedPrinciple(principle=_to_principle(record), score=float(score))
            for record, score in rows
        ]
