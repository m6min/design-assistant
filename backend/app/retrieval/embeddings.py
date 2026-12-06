"""Local English embedding helper using fastembed (384-dim bge-small-en-v1.5)."""
from functools import lru_cache

from fastembed import TextEmbedding

from app.core.config import get_settings

DEFAULT_MODEL = "BAAI/bge-small-en-v1.5"

@lru_cache
def _get_model(model_name: str = DEFAULT_MODEL) -> TextEmbedding:
    return TextEmbedding(model_name=model_name)

def embed_text(text: str) -> list[float]:
    model_name = get_settings().embedding_model or DEFAULT_MODEL
    vec = next(_get_model(model_name).embed([text]))
    return vec.tolist()
