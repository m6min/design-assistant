"""Builds the configured retriever."""
from app.core.config import Settings
from app.retrieval.base import Retriever
from app.retrieval.fake import FakeRetriever
from app.retrieval.fts import FTSRetriever
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.vector import VectorRetriever


def get_retriever(settings: Settings) -> Retriever:
    if settings.retriever == "fake":
        return FakeRetriever()
    if settings.retriever == "hybrid":
        return HybridRetriever(FTSRetriever(), VectorRetriever())
    raise ValueError(f"Unknown retriever: {settings.retriever}")
