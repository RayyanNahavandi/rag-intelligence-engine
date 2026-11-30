# RAG Intelligence Engine

A document question-answering service focused on a practical question: can a system find useful passages and keep its answer grounded in them?

I am building this in steps. The current baseline covers document parsing, chunking, local embeddings, hybrid retrieval, optional reranking, and Claude-based answer generation. It is deliberately explicit about what is not handled yet.

## Current workflow

1. Upload a PDF, DOCX, TXT, or Markdown file.
2. Extract text while preserving PDF page numbers.
3. Split the text into overlapping chunks.
4. Embed chunks locally with Sentence Transformers.
5. Store documents, chunks, and vectors in PostgreSQL with pgvector.
6. Retrieve candidates with semantic search and PostgreSQL full-text search.
7. Merge ranked results with reciprocal rank fusion; optionally rerank them.
8. Ask Claude to answer from the retrieved passages and return source metadata.

There are two query paths:
- \`POST /retrieve\` returns ranked passages without calling an LLM. This is useful for inspecting retrieval and running repeatable evaluations.
- \`POST /ask\` sends the retrieved passages to Claude and returns an answer with source metadata.

The first version uses a simple word-based chunker. I want to benchmark alternatives before adding more complicated parsing or chunking logic.

## Local setup

Requirements: Python 3.11+ and Docker Desktop.

~~~powershell
git clone https://github.com/RayyanNahavandi/rag-intelligence-engine.git
cd rag-intelligence-engine
Copy-Item .env.example .env
# Add your Anthropic key to .env if you want generated answers.
docker compose up --build
~~~

The Docker image installs the embedding extra. The API runs at http://localhost:8000. Interactive docs are at http://localhost:8000/docs.

## Try it

The repository includes a small sample security note. Upload it:

~~~powershell
curl.exe -X POST "http://localhost:8000/documents" -F "file=@./examples/security_basics.md"
~~~

Copy the returned \`document_id\` if you want to scope later requests to this document.

Retrieve passages without a model call:

~~~powershell
curl.exe -X POST "http://localhost:8000/retrieve" -H "Content-Type: application/json" -d '{"query":"What is the principle of least privilege?","top_k":5}'
~~~

Ask Claude to write an answer from the retrieved passages:

~~~powershell
curl.exe -X POST "http://localhost:8000/ask" -H "Content-Type: application/json" -d '{"query":"What is the principle of least privilege?","top_k":5}'
~~~

## Why hybrid retrieval?

Semantic retrieval is useful when a question and a passage use different wording. Lexical search is often better for exact identifiers, names, and technical terms. The service keeps both ranked lists and combines them with reciprocal rank fusion instead of mixing unrelated raw scores.

The optional cross-encoder reranker is a second-stage step. It scores the query and each retrieved passage together, after the cheaper retrieval stage has reduced the candidate set.

## Project layout

- \`src/rag_engine/documents.py\`: file parsing
- \`src/rag_engine/chunking.py\`: chunk boundaries and overlap
- \`src/rag_engine/embeddings.py\`: local embedding model
- \`src/rag_engine/retrieval.py\`: semantic search, lexical search, fusion, reranking
- \`src/rag_engine/answering.py\`: grounded answer generation
- \`src/rag_engine/api.py\`: HTTP endpoints
- \`tests/\`: unit tests that do not need a database or API key

## Development

For linting and unit tests without installing PyTorch:

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
ruff check .
~~~

To run the API directly outside Docker, install the embedding extra too:

~~~powershell
pip install -e ".[dev,embeddings]"
uvicorn rag_engine.api:app --reload
~~~

## Known gaps

This is a learning and portfolio project, not a hardened multi-user document platform yet.

- There is no authentication or tenant isolation. Do not expose it publicly or upload confidential material.
- Scanned PDFs need OCR; the current parser handles extractable text.
- DOCX extraction currently reads paragraphs, not tables, headers, or footers.
- Citation labels are requested from the model; they are not yet independently checked against the answer.
- There is no document deletion, background job queue, or ingestion progress tracking.
- The vector column is sized for the default 384-dimensional embedding model. A different model needs a schema migration.

## Next experiments

I want to compare chunk size, overlap, embedding model, semantic-only retrieval, hybrid retrieval, and reranking on a fixed dataset. The companion project, [LLM Evaluation Lab](https://github.com/RayyanNahavandi/llm-evaluation-lab), is where those measurements will live.
