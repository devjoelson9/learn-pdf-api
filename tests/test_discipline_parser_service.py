from app.services.discipline_parser import DisciplineParserService


def test_parse_identifies_disciplines_in_multiple_formats() -> None:
    section = "\n".join(
        [
            "PORTUGUÊS",
            "Ortografia; Pontuação; Crase;",
            "Matemática:",
            "• Razão e proporção",
            "• Porcentagem",
            "I - Direito Constitucional",
            "1. Constituição Federal",
            "2. Direitos e garantias fundamentais",
        ]
    )

    parser = DisciplineParserService()
    result = parser.parse([section])

    names = [item.nome for item in result]

    assert "Português" in names
    assert "Matemática" in names
    assert "Direito Constitucional" in names
    assert all(item.assuntos == [] for item in result)


def test_parse_deduplicates_repeated_disciplines() -> None:
    section = "\n".join(
        [
            "Português:",
            "PORTUGUÊS",
            "1. Português",
            "I - Português",
            "Matemática",
        ]
    )

    parser = DisciplineParserService()
    result = parser.parse([section])

    names = [item.nome for item in result]

    assert names == ["Português", "Matemática"]


def test_extract_heading_returns_none_for_non_heading_text() -> None:
    parser = DisciplineParserService()

    assert parser.extract_heading("Este item deve ser estudado conforme edital.") is None


def test_parse_accepts_longer_discipline_names() -> None:
    parser = DisciplineParserService()

    section = "Noções de Direito Administrativo e Legislação Aplicada"
    result = parser.parse([section])

    assert len(result) == 1
    assert result[0].nome == "Noções de Direito Administrativo e Legislação Aplicada"
