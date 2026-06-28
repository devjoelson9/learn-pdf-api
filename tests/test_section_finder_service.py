from app.services.section_finder import SectionFinderService


def test_find_relevant_sections_returns_only_program_content_slice() -> None:
    text = "\n".join(
        [
            "EDITAL 01/2026",
            "DISPOSIÇÕES GERAIS",
            "CONTEÚDO PROGRAMÁTICO",
            "LÍNGUA PORTUGUESA",
            "Ortografia; Pontuação; Crase.",
            "CRONOGRAMA",
            "Inscrições e datas",
        ]
    )

    result = SectionFinderService().find_relevant_sections(text)

    assert len(result) == 1
    assert "CONTEÚDO PROGRAMÁTICO" in result[0]
    assert "LÍNGUA PORTUGUESA" in result[0]
    assert "CRONOGRAMA" not in result[0]


def test_find_relevant_sections_returns_full_text_when_no_start_found() -> None:
    text = "Introdução\nRegras\nSem seção específica"

    result = SectionFinderService().find_relevant_sections(text)

    assert result == [text]


def test_find_relevant_sections_prioritizes_best_candidate() -> None:
    text = "\n".join(
        [
            "PROGRAMA",
            "Texto curto",
            "CONTEÚDO PROGRAMÁTICO",
            "1. Português",
            "2. Matemática",
            "ANEXO I",
            "Tabela",
        ]
    )

    result = SectionFinderService().find_relevant_sections(text)

    assert len(result) == 1
    assert result[0].startswith("CONTEÚDO PROGRAMÁTICO")
