from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    index: int


def chunk_text(text: str, size: int, overlap: int) -> list[Chunk]:
    text = " ".join(text.split())
    if not text:
        return []

    chunks: list[Chunk] = []
    start = 0
    i = 0
    while start < len(text):
        end = min(len(text), start + size)
        chunks.append(Chunk(text=text[start:end], index=i))
        if end >= len(text):
            break
        start = max(0, end - overlap)
        i += 1
    return chunks
