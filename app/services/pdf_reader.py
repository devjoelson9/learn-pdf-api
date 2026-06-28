from pathlib import Path

import fitz
import pdfplumber


class PdfReaderError(Exception):
    """Exceção base para erros de leitura de PDF."""


class PdfCorruptedError(PdfReaderError):
    """Erro lançado quando o PDF está corrompido ou ilegível."""


class PdfExtractionError(PdfReaderError):
    """Erro lançado quando o texto não pode ser extraído de forma consistente."""


class PdfReaderService:
    """Serviço responsável por extrair texto de arquivos PDF.

    Estratégia:
    1. Usa PyMuPDF como leitor primário.
    2. Em falha de extração por página, tenta pdfplumber como fallback.
    3. Ignora páginas completamente vazias.
    4. Retorna o conteúdo consolidado em uma única string.
    """

    def read_text(self, pdf_path: Path) -> str:
        """Lê todas as páginas do PDF e devolve o texto completo.

        Args:
            pdf_path: Caminho do arquivo PDF.

        Returns:
            Texto consolidado do documento.

        Raises:
            FileNotFoundError: Quando o arquivo não existe.
            PdfCorruptedError: Quando o PDF não pode ser aberto ou está corrompido.
            PdfExtractionError: Quando ocorre erro inesperado durante extração.
        """
        self._ensure_file_exists(pdf_path)

        try:
            with fitz.open(pdf_path) as pymupdf_doc, pdfplumber.open(pdf_path) as plumber_doc:
                pages_text = self._extract_all_pages(pymupdf_doc, plumber_doc)
        except (fitz.FileDataError, fitz.EmptyFileError, fitz.FileNotFoundError, ValueError) as exc:
            raise PdfCorruptedError(f"PDF inválido, vazio ou corrompido: {pdf_path}") from exc
        except Exception as exc:
            raise PdfExtractionError(
                f"Erro inesperado ao extrair conteúdo do PDF: {pdf_path}"
            ) from exc

        return "\n\n".join(pages_text)

    def _ensure_file_exists(self, pdf_path: Path) -> None:
        if not pdf_path.exists() or not pdf_path.is_file():
            raise FileNotFoundError(f"Arquivo PDF não encontrado: {pdf_path}")

    def _extract_all_pages(
        self,
        pymupdf_doc: fitz.Document,
        plumber_doc: pdfplumber.PDF,
    ) -> list[str]:
        pages_text: list[str] = []

        for page_index in range(pymupdf_doc.page_count):
            page_text = self._extract_page_with_fallback(
                pymupdf_doc=pymupdf_doc,
                plumber_doc=plumber_doc,
                page_index=page_index,
            )

            if self._is_non_empty(page_text):
                pages_text.append(page_text.strip())

        return pages_text

    def _extract_page_with_fallback(
        self,
        pymupdf_doc: fitz.Document,
        plumber_doc: pdfplumber.PDF,
        page_index: int,
    ) -> str:
        primary_text = self._extract_page_with_pymupdf(pymupdf_doc, page_index)
        if self._is_non_empty(primary_text):
            return primary_text

        fallback_text = self._extract_page_with_pdfplumber(plumber_doc, page_index)
        return fallback_text

    def _extract_page_with_pymupdf(self, doc: fitz.Document, page_index: int) -> str:
        try:
            page = doc.load_page(page_index)
            return page.get_text("text") or ""
        except Exception:
            return ""

    def _extract_page_with_pdfplumber(
        self,
        doc: pdfplumber.PDF,
        page_index: int,
    ) -> str:
        try:
            page = doc.pages[page_index]
            return page.extract_text() or ""
        except Exception as exc:
            # Se ambos extratores falham para a mesma página, há alto indício de corrupção.
            raise PdfCorruptedError(
                f"Falha ao extrair texto da página {page_index + 1}."
            ) from exc

    def _is_non_empty(self, text: str) -> bool:
        return bool(text and text.strip())
