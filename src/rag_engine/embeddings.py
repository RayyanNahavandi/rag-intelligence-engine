from functools import lru_cache

from rag_engine.config import settings


@lru_cache
def get_embedding_model():
    # Load PyTorch and Sentence Transformers only when the first embedding is requested.
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.embedding_model)


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    vectors = get_embedding_model().encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    return vectors.tolist()
