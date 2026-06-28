from pathlib import Path

import fitz


def create_sample_pdf(pdf_path: Path, pages: list[str | None]) -> Path:
    """Cria um PDF de exemplo com textos por página para testes.

    Cada item da lista representa uma página.
    - str não vazia: texto inserido na página.
    - None ou string vazia: página em branco.
    """
    doc = fitz.open()

    for page_text in pages:
        page = doc.new_page()
        if page_text:
            page.insert_text((72, 72), page_text)

    doc.save(pdf_path)
    doc.close()
    return pdf_path
