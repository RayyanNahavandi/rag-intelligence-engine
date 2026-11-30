from sqlalchemy.orm import Session

from rag_engine.chunking import chunk_pages
from rag_engine.config import settings
from rag_engine.documents import extract_pages
from rag_engine.embeddings import embed_texts
from rag_engine.models import Chunk, Document


def ingest_file(session: Session, filename: str, content: bytes) -> tuple[Document, int]:
    pages = extract_pages(filename, content)
    chunks = chunk_pages(
        pages,
        chunk_size_words=settings.chunk_size_words,
        overlap_words=settings.chunk_overlap_words,
    )
    if not chunks:
        raise ValueError("No extractable text was found in the uploaded file.")

    vectors = embed_texts([chunk.text for chunk in chunks])
    document = Document(filename=filename)
    session.add(document)
    session.flush()

    session.add_all(
        [
            Chunk(
                document_id=document.id,
                page_number=chunk.page_number,
                content=chunk.text,
                embedding=vector,
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
    )
    session.commit()
    session.refresh(document)
    return document, len(chunks)
