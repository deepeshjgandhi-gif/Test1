from __future__ import annotations

import json
import uuid
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel
from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

from .config import settings
from .embedder import OllamaEmbedder
from .parsers import parse_file
from .rag import chunk_text

app = FastAPI(title="Stock Research RAG API")
embedder = OllamaEmbedder(settings.ollama_base_url, settings.ollama_embed_model)
qdrant = QdrantClient(url=settings.qdrant_url)


class QueryRequest(BaseModel):
    question: str
    ticker: str | None = None


@app.on_event("startup")
def startup() -> None:
    collections = [c.name for c in qdrant.get_collections().collections]
    if settings.qdrant_collection not in collections:
        qdrant.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=qm.VectorParams(size=768, distance=qm.Distance.COSINE),
        )


@app.post("/ingest")
async def ingest() -> dict:
    raw_dir = Path(settings.data_raw_dir)
    processed_dir = Path(settings.data_processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)

    points = []
    ingested = 0

    for path in raw_dir.rglob("*"):
        if not path.is_file():
            continue
        text = parse_file(path)
        if not text.strip():
            continue

        metadata = {
            "filename": path.name,
            "source_path": str(path),
            "ticker": path.name.split("_")[0] if "_" in path.name else None,
        }

        chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)

        saved = {
            "file": str(path),
            "chunks": [{"index": c.index, "text": c.text} for c in chunks],
            "metadata": metadata,
        }
        (processed_dir / f"{path.stem}.json").write_text(json.dumps(saved, indent=2))

        for c in chunks:
            vector = await embedder.embed(c.text)
            points.append(
                qm.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vector,
                    payload={**metadata, "chunk_index": c.index, "text": c.text},
                )
            )

        ingested += 1

    if points:
        qdrant.upsert(collection_name=settings.qdrant_collection, points=points)

    return {"files_ingested": ingested, "points_written": len(points)}


@app.post("/query")
async def query(req: QueryRequest) -> dict:
    qvec = await embedder.embed(req.question)

    filt = None
    if req.ticker:
        filt = qm.Filter(
            must=[qm.FieldCondition(key="ticker", match=qm.MatchValue(value=req.ticker))]
        )

    results = qdrant.search(
        collection_name=settings.qdrant_collection,
        query_vector=qvec,
        query_filter=filt,
        limit=settings.top_k,
    )

    contexts = [
        {
            "score": r.score,
            "filename": r.payload.get("filename"),
            "chunk_index": r.payload.get("chunk_index"),
            "text": r.payload.get("text"),
        }
        for r in results
    ]

    return {"question": req.question, "contexts": contexts}
