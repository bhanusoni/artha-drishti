"""Tests for artha_drishti.extractor — text cleaning and extraction."""

from pathlib import Path

from artha_drishti.extractor import clean_text, extract_from_txt, extract_text


def test_clean_text_collapses_blank_lines() -> None:
    raw = "line one\n\n\n\nline two"
    result = clean_text(raw)
    assert "\n\n\n" not in result
    assert "line one" in result
    assert "line two" in result


def test_clean_text_removes_page_numbers() -> None:
    raw = "Some content\n   42   \nMore content"
    result = clean_text(raw)
    assert "42" not in result


def test_clean_text_collapses_horizontal_whitespace() -> None:
    raw = "word1    word2\tword3"
    result = clean_text(raw)
    assert "  " not in result


def test_extract_from_txt_reads_file(tmp_path: Path) -> None:
    f = tmp_path / "report.txt"
    f.write_text("Revenue grew 12% YoY.", encoding="utf-8")
    result = extract_from_txt(str(f))
    assert "Revenue grew" in result


def test_extract_from_txt_handles_empty_file(tmp_path: Path) -> None:
    f = tmp_path / "empty.txt"
    f.write_text("", encoding="utf-8")
    result = extract_from_txt(str(f))
    assert result == ""


def test_extract_from_txt_handles_missing_file() -> None:
    result = extract_from_txt("/nonexistent/path/file.txt")
    assert result == ""


def test_extract_text_creates_sidecar(tmp_path: Path) -> None:
    f = tmp_path / "raw.txt"
    f.write_text("Q2 results: EPS beat by 5%.", encoding="utf-8")
    extract_text(str(f))
    sidecar = tmp_path / "extracted.txt"
    assert sidecar.exists()
    assert "EPS beat" in sidecar.read_text()


def test_extract_text_uses_existing_sidecar(tmp_path: Path) -> None:
    f = tmp_path / "raw.txt"
    f.write_text("new content", encoding="utf-8")
    sidecar = tmp_path / "extracted.txt"
    sidecar.write_text("cached content", encoding="utf-8")
    result = extract_text(str(f))
    assert result == "cached content"
