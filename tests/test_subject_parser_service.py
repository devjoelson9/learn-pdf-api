from app.models.schemas import Discipline
from app.services.subject_parser import SubjectParserService


def test_parse_extracts_topics_with_separators_bullets_and_enumeration() -> None:
    sections = [
        "\n".join(
            [
                "Português:",
                "Ortografia; Pontuação; Crase;",
                "• Interpretação de texto",
                "1. Figuras de linguagem",
                "Matemática",
                "- Números inteiros",
                "- Frações",
            ]
        )
    ]

    disciplinas = [
        Discipline(nome="Português", assuntos=[]),
        Discipline(nome="Matemática", assuntos=[]),
    ]

    result = SubjectParserService().parse(sections, disciplinas)

    portugues = next(item for item in result if item.nome == "Português")
    matematica = next(item for item in result if item.nome == "Matemática")

    assert portugues.assuntos == [
        "Ortografia",
        "Pontuação",
        "Crase",
        "Interpretação de texto",
        "Figuras de linguagem",
    ]
    assert matematica.assuntos == ["Números inteiros", "Frações"]


def test_parse_deduplicates_topics_and_merges_existing_topics() -> None:
    sections = ["Português:\nOrtografia\nPontuação\nPontuação\n• Crase"]
    disciplinas = [Discipline(nome="Português", assuntos=["Ortografia"])]

    result = SubjectParserService().parse(sections, disciplinas)

    assert result[0].assuntos == ["Ortografia", "Pontuação", "Crase"]


def test_parse_ignores_content_without_detected_discipline() -> None:
    sections = ["Conhecimentos Gerais:\nHistória do Brasil\nGeografia"]
    disciplinas = [Discipline(nome="Português", assuntos=[])]

    result = SubjectParserService().parse(sections, disciplinas)

    assert result[0].assuntos == []
