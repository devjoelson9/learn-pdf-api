from pathlib import Path

import pytest

from app.services.pdf_reader import PdfCorruptedError, PdfExtractionError, PdfReaderService
from tests.helpers.pdf_factory import create_sample_pdf


def test_read_text_returns_single_string_and_ignores_empty_pages(tmp_path: Path) -> None:
    pdf_path = tmp_path / "edital.pdf"
    create_sample_pdf(pdf_path, ["LÍNGUA PORTUGUESA", None, "MATEMÁTICA"])

    service = PdfReaderService()
    content = service.read_text(pdf_path)

    assert isinstance(content, str)
    assert "LÍNGUA PORTUGUESA" in content
    assert "MATEMÁTICA" in content


def test_read_text_raises_for_missing_file(tmp_path: Path) -> None:
    service = PdfReaderService()

    with pytest.raises(FileNotFoundError):
        service.read_text(tmp_path / "nao_existe.pdf")


def test_read_text_raises_for_corrupted_pdf(tmp_path: Path) -> None:
    broken_pdf = tmp_path / "corrompido.pdf"
    broken_pdf.write_bytes(b"isto nao e um pdf valido")

    service = PdfReaderService()

    with pytest.raises(PdfCorruptedError):
        service.read_text(broken_pdf)


def test_read_text_uses_fallback_when_primary_extractor_fails(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    pdf_path = tmp_path / "fallback.pdf"
    create_sample_pdf(pdf_path, ["pagina 1"])

    service = PdfReaderService()

    monkeypatch.setattr(service, "_extract_page_with_pymupdf", lambda *_args, **_kwargs: "")
    monkeypatch.setattr(
        service,
        "_extract_page_with_pdfplumber",
        lambda *_args, **_kwargs: "Texto vindo do fallback",
    )

    content = service.read_text(pdf_path)

    assert content == "Texto vindo do fallback"


def test_read_text_wraps_unexpected_errors_as_pdf_extraction_error(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    pdf_path = tmp_path / "erro_inesperado.pdf"
    create_sample_pdf(pdf_path, ["pagina 1"])

    service = PdfReaderService()

    def raise_unexpected(*_args, **_kwargs):
        raise RuntimeError("falha inesperada")

    monkeypatch.setattr(service, "_extract_all_pages", raise_unexpected)

    with pytest.raises(PdfExtractionError):
        service.read_text(pdf_path)
