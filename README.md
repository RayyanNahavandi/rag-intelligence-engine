# RAG Intelligence Engine

A document question-answering service built to make retrieval quality visible. The goal is not just to produce an answer, but to retrieve useful evidence, keep the answer grounded in that evidence, and make the source trail easy to inspect.

This repository is an evolving engineering project. The first milestone is a small, understandable service with a replaceable retrieval pipeline and a testable core.

## Current scope

- Ingest PDF, DOCX, TXT, and Markdown files.
- Preserve PDF page numbers for source references.
- Split text into overlapping chunks.
- Create local embeddings with Sentence Transformers.
- Store vectors in PostgreSQL using pgvector.
- Combine semantic and PostgreSQL full-text rankings with reciprocal rank fusion.
- Optionally rerank candidates with a cross-encoder.
- Generate source-aware answers with Claude when an API key is configured.

## Architecture

~~~text
File upload
   |
   v
Text extraction -> Chunking -> Embeddings
                                |
                                v
                         PostgreSQL/pgvector
                                |
Question -> Semantic search + PostgreSQL full-text search
                                |
                                v
                     Reciprocal rank fusion
                                |
                       Optional reranking
                                |
                                v
                    Claude answer generation
                                |
                                v
                Answer + source metadata (filename/page)
~~~

## Run locally

Requirements: Docker Desktop and Docker Compose.

~~~powershell
git clone https://github.com/RayyanNahavandi/rag-intelligence-engine.git
cd rag-intelligence-engine
Copy-Item .env.example .env
docker compose up --build
~~~

Add an Anthropic API key to the local .env file to enable answer generation. Keep this file private; it is ignored by Git.

~~~text
ANTHROPIC_API_KEY=your-key-here
~~~

The API runs at http://localhost:8000. Open http://localhost:8000/docs for the interactive API documentation.

## Try it

Upload a document:

~~~powershell
curl.exe -X POST http://localhost:8000/documents -F "file=@./notes.pdf"
~~~

Ask a question:

~~~powershell
curl.exe -X POST http://localhost:8000/ask -H "Content-Type: application/json" -d '{"query":"What does the document say about access control?","top_k":5}'
~~~

The upload response includes a document ID. Supplying that ID in an ask request scopes retrieval to the selected document.

## Development setup

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
ruff check .
~~~

For local development without Compose, run PostgreSQL with pgvector enabled and set DATABASE_URL in your environment before starting the API with Uvicorn.

## Design notes

**Why hybrid retrieval?** Embeddings help when a question uses different words from the source. Lexical search can be stronger for exact identifiers, product names, and technical phrases. Reciprocal rank fusion combines rankings without pretending that their raw scores share a scale.

**Why keep source metadata?** A response is easier to verify when each retrieved passage retains its filename and, when available, its page number.

**Why local embeddings?** The default embedding model runs locally, so document ingestion does not require sending document text to an embedding API.

## Known limitations

- This is a local-development baseline, not a hosted multi-user service.
- There is no authentication or tenant isolation. Do not expose it to the public internet or upload confidential material.
- Scanned PDFs need OCR, which is not included yet.
- Chunking is word-based; structure-aware and token-aware strategies are future experiments.
- Citation labels are requested from the model but are not independently validated yet.
- Document deletion, background ingestion, and migrations are not implemented yet.

## Next experiments

1. Compare chunk sizes and overlap on a fixed, human-checked question set.
2. Measure Recall@K, MRR, and nDCG for semantic, lexical, and hybrid retrieval.
3. Measure the incremental value of cross-encoder reranking.
4. Validate cited source labels against the passages actually returned.
5. Add deletion and ingestion status tracking.

The companion evaluation project is [LLM Evaluation Lab](https://github.com/RayyanNahavandi/llm-evaluation-lab).