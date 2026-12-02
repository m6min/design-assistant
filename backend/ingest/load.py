"""Step 7: compute embeddings and upsert into PostgreSQL (hash-based, idempotent)."""
import hashlib


def principle_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load(principles: list) -> None:
    # TODO(phase-1): upsert only rows whose hash changed.
    raise NotImplementedError


if __name__ == "__main__":
    print("load: not implemented yet")
