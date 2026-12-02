"""Retriever interface. Every search strategy implements this."""
from typing import Protocol

from app.schemas.principle import RetrievedPrinciple


class Retriever(Protocol):
    def search(self, topics: list[str], limit: int = 10) -> list[RetrievedPrinciple]: ...
