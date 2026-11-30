from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from rag_engine.answering import generate_answer
from rag_engine.config import settings
from rag_engine.db import SessionLocal, init_db
from rag_engine.ingestion import ingest_file
from rag_engine.models import Chunk
from rag_engine.retrieval import search_chunks


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="RAG Intelligence Engine",
    description="Document ingestion and source-aware question answering.",
    version="0.1.0",
    lifespan=lifespan,
)


class AskRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    document_id: str | None = None
    top_k: int = Field(default=5, ge=1, le=10)
    rerank: bool = False


class SourceResponse(BaseModel):
    label: str
    filename: str
    page_number: int | None
    chunk_id: int


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents")
async def upload_document(file: Annotated[UploadFile, File()]) -> dict[str, str | int]:
    filename = file.filename or "upload"
    content = await file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="File exceeds the 15 MB upload limit.")

    try:
        with SessionLocal() as session:
            document, chunk_count = ingest_file(session, filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Document ingestion failed.") from exc

    return {
        "document_id": document.id,
        "filename": document.filename,
        "chunks_created": chunk_count,
    }


@app.post("/retrieve")
def retrieve(request: AskRequest) -> dict:
    """Return ranked passages without calling an LLM, for evaluation and debugging."""
    with SessionLocal() as session:
        chunks: list[Chunk] = search_chunks(
            session,
            request.query,
            top_k=request.top_k,
            document_id=request.document_id,
            rerank=request.rerank,
        )
        return {
            "query": request.query,
            "results": [
                {
                    "chunk_id": chunk.id,
                    "filename": chunk.document.filename,
                    "page_number": chunk.page_number,
                    "content": chunk.content,
                }
                for chunk in chunks
            ],
        }


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    try:
        with SessionLocal() as session:
            chunks: list[Chunk] = search_chunks(
                session,
                request.query,
                top_k=request.top_k,
                document_id=request.document_id,
                rerank=request.rerank,
            )
            if not chunks:
                return AskResponse(
                    answer="I could not find relevant passages in the indexed documents.",
                    sources=[],
                )

            answer = generate_answer(request.query, chunks)
            sources = [
                SourceResponse(
                    label=f"S{index}",
                    filename=chunk.document.filename,
                    page_number=chunk.page_number,
                    chunk_id=chunk.id,
                )
                for index, chunk in enumerate(chunks, start=1)
            ]
            return AskResponse(answer=answer, sources=sources)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Question answering failed.") from exc
