from __future__ import annotations

from pathlib import Path
from bs4 import BeautifulSoup
from pypdf import PdfReader


def parse_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".csv"}:
        return path.read_text(errors="ignore")
    if suffix in {".html", ".htm"}:
        html = path.read_text(errors="ignore")
        soup = BeautifulSoup(html, "html.parser")
        return soup.get_text("\n")
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        pages = [p.extract_text() or "" for p in reader.pages]
        return "\n".join(pages)
    if suffix in {".png", ".jpg", ".jpeg", ".webp"}:
        # Placeholder for OCR integration.
        return f"[IMAGE_PLACEHOLDER] {path.name}"
    return ""
