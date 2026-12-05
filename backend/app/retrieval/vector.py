"""Phase 2: pgvector cosine similarity search."""
from sqlalchemy import select

from app.core.db import SessionLocal
from app.models.principle import PrincipleRecord
from app.retrieval.embeddings import embed_text
from app.schemas.principle import Principle, RetrievedPrinciple


class VectorRetriever:
    def search(self, topics: list[str], limit: int = 10) -> list[RetrievedPrinciple]:
        query_text = ", ".join(t.strip() for t in topics if t.strip())
        if not query_text:
            return []

        query_vec = embed_text(query_text)
        distance = PrincipleRecord.embedding.cosine_distance(query_vec)

        stmt = (
            select(PrincipleRecord, distance.label("distance"))
            .where(PrincipleRecord.embedding.is_not(None))
            .order_by(distance.asc())
            .limit(limit)
        )

        with SessionLocal() as db:
            rows = db.execute(stmt).all()

        # GÖREV: `rows` içindeki her `(record, dist)` ikilisini
        # `RetrievedPrinciple` listesine çevirip döndür.
        # İpucu: mesafe küçükse benzerlik büyüktür -> score = 1.0 - float(dist)
        return [
            RetrievedPrinciple(principle=Principle.model_validate(record, from_attributes=True),
                            score=1.0 - float(dist))
            for record, dist in rows
        ]