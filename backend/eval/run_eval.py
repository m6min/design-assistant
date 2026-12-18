"""Retrieval evaluation: compares FTS, Vector, and Hybrid (RRF) on Recall@k (k=1, 3, 5, 10)."""
import json
import time
from pathlib import Path

from app.retrieval.base import Retriever
from app.retrieval.embeddings import embed_text
from app.retrieval.fts import FTSRetriever
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.vector import VectorRetriever
from eval.metrics import recall_at_k

EVAL_FILE = Path(__file__).resolve().parent / "retrieval_eval.json"
KS = (1, 3, 5, 10)


def evaluate_retriever(name: str, retriever: Retriever, cases: list[dict]) -> dict:
    recalls: dict[int, list[float]] = {k: [] for k in KS}
    latencies_ms: list[float] = []
    missed: list[str] = []

    for case in cases:
        t0 = time.perf_counter()
        results = retriever.search(case["topics"], limit=max(KS))
        latencies_ms.append((time.perf_counter() - t0) * 1000)

        retrieved_ids = [r.principle.id for r in results]
        expected = set(case["expected_ids"])

        for k in KS:
            recalls[k].append(recall_at_k(retrieved_ids, expected, k=k))
        if recalls[max(KS)][-1] < 1.0:
            missed.append(case["id"])

    n = len(cases) or 1
    return {
        "name": name,
        "recalls": {k: sum(vals) / n for k, vals in recalls.items()},
        "avg_ms": sum(latencies_ms) / n,
        "missed": missed,
    }


def main() -> None:
    cases = json.loads(EVAL_FILE.read_text(encoding="utf-8"))

    # Warm up the local embedding model once so cold-start doesn't skew latency.
    embed_text("warmup")

    fts = FTSRetriever()
    vector = VectorRetriever()
    strategies: list[tuple[str, Retriever]] = [
        ("PostgreSQL FTS", fts),
        ("pgvector (bge-small)", vector),
        ("Hybrid (FTS + Vector + RRF)", HybridRetriever(fts, vector)),
    ]

    print(f"Running retrieval eval on {len(cases)} queries...\n")
    print("| Strategy | Recall@1 | Recall@3 | Recall@5 | Recall@10 | Avg Latency (ms) | Missed |")
    print("|---|---:|---:|---:|---:|---:|---|")
    for name, retriever in strategies:
        res = evaluate_retriever(name, retriever, cases)
        r = res["recalls"]
        missed_str = ", ".join(res["missed"]) if res["missed"] else "None"
        print(
            f"| {res['name']} | {r[1]:.1%} | {r[3]:.1%} | {r[5]:.1%} | {r[10]:.1%} "
            f"| {res['avg_ms']:.1f} | {missed_str} |"
        )


if __name__ == "__main__":
    main()
