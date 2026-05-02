# Local Stock Research Copilot (Ollama + OpenWebUI)

This project gives you a local, private AI workflow for stock-market research notes using:

- **Ollama** (Qwen model for reasoning and generation)
- **OpenWebUI** (search/chat interface)
- **Qdrant** (vector database for retrieval)
- **Python ingest pipeline** (process filings, transcripts, notes, and images)

It is built so you can open this folder in **Cursor**, customize quickly, and run with Docker.

---

## What this does

1. Ingest your raw research files (`pdf`, `txt`, `md`, `html`, `csv`, images).
2. Convert them into normalized documents + metadata.
3. Chunk and embed text locally.
4. Store vectors in Qdrant.
5. Query from OpenWebUI through a retrieval API.

---

## Import + Configure (Step-by-step)

If you are completely new, use **`INSTALL_NEWBIE.md`** first for a beginner-friendly walkthrough.


## 0) Prerequisites

You said you already have these running: Ollama, Docker, OpenWebUI, Cursor.

Confirm quickly:

```bash
ollama list
docker ps
```

## 1) Import into Cursor

1. Save this repo to your machine.
2. Open **Cursor** → **File** → **Open Folder** → pick this folder.
3. In Cursor terminal, run from repo root:

```bash
cp backend/.env.example backend/.env
```

## 2) Configure `.env`

Edit `backend/.env` and verify values:

```env
APP_ENV=dev
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_EMBED_MODEL=nomic-embed-text
QDRANT_URL=http://qdrant:6333
QDRANT_COLLECTION=stock_research
DATA_RAW_DIR=/app/data/raw
DATA_PROCESSED_DIR=/app/data/processed
CHUNK_SIZE=900
CHUNK_OVERLAP=120
TOP_K=6
```

If OpenWebUI and this API are both Dockerized, keep `host.docker.internal`.
If your API runs directly on host, use `http://localhost:11434` for Ollama.

## 3) Pull required Ollama models

```bash
ollama pull qwen2.5:14b
ollama pull nomic-embed-text
```

## 4) Start backend stack

From repo root:

```bash
docker compose -f docker-compose.yml up -d qdrant
docker compose -f docker-compose.yml up -d api
```

Check API is up:

```bash
curl http://localhost:8010/docs
```

## 5) Add your research files

Put your files under:

- `data/raw/`

Recommended naming format (improves filtering):

- `NVDA_2026Q1_10Q.pdf`
- `AAPL_2026-01-28_earnings_call.txt`
- `MSFT_2026-04-20_management_notes.md`

## 6) Run ingestion

```bash
curl -X POST http://localhost:8010/ingest
```

You should get JSON like:

```json
{"files_ingested": 12, "points_written": 430}
```

## 7) Configure OpenWebUI to use this backend

### Option A: OpenWebUI function/tool calling

Create a tool in OpenWebUI that calls:

- **Method**: `POST`
- **URL**: `http://host.docker.internal:8010/query` (if OpenWebUI runs in Docker)
- **URL**: `http://localhost:8010/query` (if OpenWebUI runs natively)
- **Body**:

```json
{
  "question": "{{prompt}}",
  "ticker": "{{ticker}}"
}
```

Then instruct your system prompt to:

1. Call this tool first.
2. Use returned `contexts` as grounded evidence.
3. Cite source chunk filename + chunk index when answering.

### Option B: Manual prompt-augmentation workflow

1. Call `/query` with user question.
2. Copy returned `contexts` into prompt under a `CONTEXT:` block.
3. Ask Qwen to answer only from context and list missing info explicitly.

---

## Repository Layout

- `docker-compose.yml` – spins up qdrant + ingestion API.
- `backend/app/main.py` – FastAPI service for ingest/search.
- `backend/app/config.py` – env configuration.
- `backend/app/embedder.py` – local embedding wrapper (Ollama embeddings endpoint).
- `backend/app/rag.py` – chunking + retrieval logic.
- `backend/app/parsers.py` – file parsers (txt/md/html/pdf/images OCR-ready placeholder).
- `backend/requirements.txt` – Python deps.
- `backend/.env.example` – config template.
- `data/raw/` – put your source documents here.
- `data/processed/` – normalized json output.

---


## OpenWebUI import file

A ready-to-import tool template is included at:

- `openwebui/stock_research_query_tool.json`

Use it as a base when creating your OpenWebUI Tool/Function.

## API endpoints

- `POST /ingest`: parse + chunk + embed + upsert to Qdrant.
- `POST /query`: semantic retrieval with optional ticker filter.

Query example:

```bash
curl -X POST http://localhost:8010/query \
  -H 'content-type: application/json' \
  -d '{"question":"What did management say about gross margin risks in the latest quarter?","ticker":"NVDA"}'
```

---

## Notes on images/filings/transcripts

- PDFs/HTML/TXT/MD are ingested now.
- Image OCR is scaffolded (`parsers.py`) so you can plug in Tesseract, PaddleOCR, or your preferred local OCR.
- Add metadata conventions in filenames as shown above for better filtering.

---

## Suggested next improvements

- Add true reranking (bge-reranker) before final context assembly.
- Add scheduled ingest jobs with `watchdog` or cron.
- Add entity extraction (ticker, quarter, guidance, risks) into structured JSON fields.
- Add source confidence scoring.
