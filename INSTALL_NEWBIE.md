# Beginner Install Guide (Windows / macOS / Linux)

This guide assumes you are starting fresh and want this running locally.

## 1) Install required apps

You need all of these installed first:

1. **Docker Desktop**
2. **Ollama**
3. **Git**
4. **Cursor** (optional, for editing)
5. **OpenWebUI** (if not already running)

---

## 2) Download this project

Open a terminal and run:

```bash
git clone <YOUR_REPO_URL>
cd Test1
```

If you already have the folder, just `cd` into it.

---

## 3) Verify Docker and Ollama are working

Run:

```bash
docker --version
ollama --version
```

If either command fails, install that app first and restart terminal.

---

## 4) Pull AI models in Ollama

Run:

```bash
ollama pull qwen2.5:14b
ollama pull nomic-embed-text
```

This can take time depending on your internet speed.

---

## 5) Create config file

From project root:

```bash
cp backend/.env.example backend/.env
```

No editing needed for default local setup.

---

## 6) Start backend services (Qdrant + API)

From project root:

```bash
cd Test1
docker compose -f docker-compose.yml up -d qdrant
docker compose -f docker-compose.yml up -d api
```

If you prefer one command, use:

```bash
./scripts/start.sh
```

Check they are running:

```bash
docker compose ps
```

---

## 7) Confirm API is live

Open in browser:

- http://localhost:8010/docs

If this opens, backend is ready.

---

## 8) Add your research files

Put your files inside:

- `data/raw/`

Examples:

- `NVDA_2026Q1_10Q.pdf`
- `AAPL_2026-01-28_earnings_call.txt`

---

## 9) Ingest your files into vector database

Run:

```bash
curl -X POST http://localhost:8010/ingest
```

Expected output example:

```json
{"files_ingested": 12, "points_written": 430}
```

---

## 10) Test a search query

Run:

```bash
curl -X POST http://localhost:8010/query \
  -H 'content-type: application/json' \
  -d '{"question":"What are the biggest risks for NVDA?","ticker":"NVDA"}'
```

You should get a JSON response with `contexts`.

---

## 11) Connect OpenWebUI

Use this file as your tool template:

- `openwebui/stock_research_query_tool.json`

Set URL based on where OpenWebUI runs:

- If OpenWebUI in Docker: `http://host.docker.internal:8010/query`
- If OpenWebUI native app: `http://localhost:8010/query`

---

## Common issues

1. **`no configuration file provided: not found`**
   - You are not in the project folder that contains `docker-compose.yml`.
   - Run `cd Test1` first, then run docker compose again.
   - Or run `docker compose -f /full/path/to/Test1/docker-compose.yml up -d qdrant api`.

2. **`connection refused` on port 8010**
   - Run `docker compose ps` and make sure `api` is up.

2. **Ollama not reachable from API**
   - Make sure Ollama desktop/app is running.
   - In `backend/.env`, keep `OLLAMA_BASE_URL=http://host.docker.internal:11434` for Dockerized API.

3. **No results in query**
   - Ensure files are in `data/raw/`.
   - Run ingest again.

4. **Windows `cp` command not found**
   - Use PowerShell:
     ```powershell
     copy backend\.env.example backend\.env
     ```

---

## Stop everything

```bash
docker compose down
```

## Start again later

```bash
docker compose up -d
```
