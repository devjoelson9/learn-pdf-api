from app.services.text_cleaner import TextCleanerService


def test_clean_removes_duplicate_spaces_and_extra_blank_lines() -> None:
    raw = "Linha   com   espacos\n\n\n\nOutra\t\tlinha"

    cleaned = TextCleanerService().clean(raw)

    assert "Linha com espacos" in cleaned
    assert "\n\n\n" not in cleaned
    assert "\t" not in cleaned


def test_clean_fixes_unnecessary_breaks_and_hyphenation() -> None:
    raw = "A adminis-\ntração publica\nmunicipal"

    cleaned = TextCleanerService().clean(raw)

    assert "administração" in cleaned
    assert "administração publica municipal" in cleaned


def test_clean_removes_repeated_headers_footers_and_page_numbers() -> None:
    raw = (
        "PREFEITURA MUNICIPAL\n"
        "Página 1 de 3\n"
        "CONTEÚDO PROGRAMÁTICO\n"
        "Português\n"
        "PREFEITURA MUNICIPAL\n"
        "Página 2 de 3\n"
        "Matemática\n"
        "PREFEITURA MUNICIPAL\n"
        "Página 3 de 3\n"
    )

    cleaned = TextCleanerService().clean(raw)

    assert "PREFEITURA MUNICIPAL" not in cleaned
    assert "Página" not in cleaned
    assert "Português" in cleaned
    assert "Matemática" in cleaned


def test_clean_preserves_line_break_between_discipline_title_and_topics() -> None:
    raw = "CONTEÚDO PROGRAMÁTICO\nPortuguês\nOrtografia; Pontuação; Crase"

    cleaned = TextCleanerService().clean(raw)

    assert "Português\nOrtografia; Pontuação; Crase" in cleaned
