import json

from app.models.schemas import Discipline
from app.services.json_builder import JsonBuilderService


def test_build_generates_expected_json_shape() -> None:
    disciplinas = [
        Discipline(
            nome="Português",
            assuntos=["Ortografia", "Pontuação", "Crase"],
        )
    ]

    payload = JsonBuilderService().build(disciplinas)

    assert payload == {
        "disciplinas": [
            {
                "nome": "Português",
                "assuntos": ["Ortografia", "Pontuação", "Crase"],
            }
        ]
    }


def test_build_cleans_and_deduplicates_topics() -> None:
    disciplinas = [
        Discipline(
            nome=" Português ",
            assuntos=[" Ortografia ", "Pontuação", "pontuação", "", "Crase  "],
        )
    ]

    payload = JsonBuilderService().build(disciplinas)

    assert payload["disciplinas"][0]["nome"] == "Português"
    assert payload["disciplinas"][0]["assuntos"] == ["Ortografia", "Pontuação", "Crase"]


def test_build_output_is_valid_json_serializable() -> None:
    disciplinas = [Discipline(nome="Informática", assuntos=["Internet", "Segurança"])]

    payload = JsonBuilderService().build(disciplinas)
    serialized = json.dumps(payload, ensure_ascii=False)

    assert '"disciplinas"' in serialized
    assert '"Informática"' in serialized
