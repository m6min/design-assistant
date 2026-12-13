"""Step 6: group near-duplicate principles by embedding similarity."""
import math

SIMILARITY_THRESHOLD = 0.92

def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    numerator = sum(ai * bi for ai,bi in zip(a,b, strict=True))
    denominator_a = math.sqrt(math.fsum(ai**2 for ai in a))
    denominator_b = math.sqrt(math.fsum(bi**2 for bi in b))
    
    if denominator_a == 0 or denominator_b == 0:
        return 0.0

    return numerator / (denominator_a * denominator_b)

def assign_groups(items: list[tuple[str, list[float]]],
                threshold: float = SIMILARITY_THRESHOLD) -> dict[str, str]:
    groups: dict[str, str] = {}
    next_group = 1

    for i in range(len(items)):
        id_a, vec_a = items[i]
        for j in range(i + 1, len(items)):
            id_b, vec_b = items[j]
            if cosine_similarity(vec_a, vec_b) < threshold:
                continue
            if id_a in groups:
                groups[id_b] = groups[id_a]
            elif id_b in groups:
                groups[id_a] = groups[id_b]
            else:
                gid = f"g-{next_group:03d}"
                groups[id_a] = groups[id_b] = gid
                next_group += 1
    return groups
