from collections import defaultdict
from functools import lru_cache

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from rag_engine.embeddings import embed_texts
from rag_engine.models import Chunk


def reciprocal_rank_fusion(
    ranked_lists: list[list[int]],
    *,
    constant: int = 60,
) -> list[tuple[int, float]]:
    """Merge ranked ID lists without assuming their raw scores are comparable."""
    scores: dict[int, float] = defaultdict(float)
    for ranked_ids in ranked_lists:
        for rank, item_id in enumerate(ranked_ids, start=1):
            scores[item_id] += 1.0 / (constant + rank)
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)


@lru_cache(maxsize=1)
def _get_cross_encoder():
    # Imported only when requested so ordinary retrieval stays lightweight.
    from sentence_transformers import CrossEncoder

    return CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def search_chunks(
    session: Session,
    query: str,
    *,
    top_k: int = 5,
    document_id: str | None = None,
    rerank: bool = False,
) -> list[Chunk]:
    query_vector = embed_texts([query])[0]
    candidate_count = max(top_k * 4, 20)

    semantic_query = select(Chunk).options(joinedload(Chunk.document))
    if document_id:
        semantic_query = semantic_query.where(Chunk.document_id == document_id)
    semantic_query = semantic_query.order_by(
        Chunk.embedding.cosine_distance(query_vector)
    ).limit(candidate_count)
    semantic_rows = list(session.scalars(semantic_query).unique())

    text_vector = func.to_tsvector("english", Chunk.content)
    text_query = func.plainto_tsquery("english", query)
    lexical_query = select(Chunk).options(joinedload(Chunk.document)).where(
        text_vector.op("@@")(text_query)
    )
    if document_id:
        lexical_query = lexical_query.where(Chunk.document_id == document_id)
    lexical_query = lexical_query.order_by(
        func.ts_rank_cd(text_vector, text_query).desc()
    ).limit(candidate_count)
    lexical_rows = list(session.scalars(lexical_query).unique())

    by_id = {chunk.id: chunk for chunk in semantic_rows + lexical_rows}
    fused = reciprocal_rank_fusion(
        [
            [chunk.id for chunk in semantic_rows],
            [chunk.id for chunk in lexical_rows],
        ]
    )
    candidates = [by_id[chunk_id] for chunk_id, _ in fused[:candidate_count]]

    if rerank and candidates:
        model = _get_cross_encoder()
        pairs = [(query, chunk.content) for chunk in candidates]
        scores = model.predict(pairs)
        candidates = [
            chunk
            for _, chunk in sorted(
                zip(scores, candidates, strict=True),
                key=lambda item: float(item[0]),
                reverse=True,
            )
        ]

    return candidates[:top_k]
