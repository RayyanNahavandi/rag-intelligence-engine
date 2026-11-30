from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    text: str
    page_number: int | None


def chunk_words(
    text: str,
    *,
    page_number: int | None,
    chunk_size_words: int,
    overlap_words: int,
) -> list[TextChunk]:
    if chunk_size_words <= 0:
        raise ValueError("chunk_size_words must be greater than zero")
    if overlap_words < 0 or overlap_words >= chunk_size_words:
        raise ValueError("overlap_words must be between zero and chunk_size_words - 1")

    words = text.split()
    if not words:
        return []

    step = chunk_size_words - overlap_words
    chunks: list[TextChunk] = []
    for start in range(0, len(words), step):
        window = words[start : start + chunk_size_words]
        if not window:
            break
        chunks.append(TextChunk(text=" ".join(window), page_number=page_number))
        if start + chunk_size_words >= len(words):
            break
    return chunks


def chunk_pages(
    pages: list[tuple[int | None, str]],
    *,
    chunk_size_words: int,
    overlap_words: int,
) -> list[TextChunk]:
    chunks: list[TextChunk] = []
    for page_number, text in pages:
        chunks.extend(
            chunk_words(
                text,
                page_number=page_number,
                chunk_size_words=chunk_size_words,
                overlap_words=overlap_words,
            )
        )
    return chunks
