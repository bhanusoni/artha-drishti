"""Converts downloaded PDF/TXT reports to clean plain text for the LLM pipeline."""

import re
from pathlib import Path

import pdfplumber

from artha_drishti.utils.logger import get_logger
from artha_drishti.utils.pipeline import pipeline_stage

logger = get_logger(__name__)


def clean_text(raw: str) -> str:
    """Remove excessive whitespace, page numbers, and common boilerplate from raw text."""
    # Collapse runs of blank lines to a single blank line
    text = re.sub(r"\n{3,}", "\n\n", raw)
    # Remove lines that are only digits (page numbers)
    text = re.sub(r"^\s*\d+\s*$", "", text, flags=re.MULTILINE)
    # Collapse horizontal whitespace
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def extract_from_pdf(file_path: str) -> str:
    """Extract text from a PDF using pdfplumber; return empty string on failure."""
    try:
        pages: list[str] = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                pages.append(page_text)
        return "\n".join(pages)
    except Exception as exc:
        logger.error(f"PDF extraction failed for {file_path}: {exc}")
        return ""


def extract_from_txt(file_path: str) -> str:
    """Read a plain-text file and return its contents; return empty string on failure."""
    try:
        return Path(file_path).read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        logger.error(f"Text read failed for {file_path}: {exc}")
        return ""


@pipeline_stage("Extractor")
def extract_text(file_path: str) -> str:
    """Extract and clean text from file_path; write sidecar extracted.txt and return text."""
    path = Path(file_path)
    sidecar = path.parent / "extracted.txt"

    if sidecar.exists():
        logger.info(f"Sidecar hit → {sidecar}")
        return sidecar.read_text(encoding="utf-8")

    if path.suffix.lower() == ".pdf":
        raw = extract_from_pdf(file_path)
    else:
        raw = extract_from_txt(file_path)

    text = clean_text(raw)

    if text:
        sidecar.write_text(text, encoding="utf-8")
        logger.info(f"Wrote {len(text)} chars → {sidecar}")
    else:
        logger.warning(f"No text extracted from {file_path}")

    return text
