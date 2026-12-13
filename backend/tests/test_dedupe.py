from ingest.dedupe import assign_groups, cosine_similarity


def test_cosine_similarity_basic() -> None:
    assert cosine_similarity([1.0, 0.0], [1.0, 0.0]) == 1.0
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == 0.0
    assert cosine_similarity([0.0, 0.0], [1.0, 0.0]) == 0.0


def test_assign_groups_clusters_near_duplicates() -> None:
    items = [
        ("p1", [1.0, 0.0]),
        ("p2", [0.99, 0.1]),  # very close to p1
        ("p3", [0.0, 1.0]),   # unrelated
    ]
    groups = assign_groups(items, threshold=0.95)
    assert groups["p1"] == groups["p2"] == "g-001"
    assert "p3" not in groups
