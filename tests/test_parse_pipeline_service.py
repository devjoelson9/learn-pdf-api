from pathlib import Path

from app.models.schemas import Discipline
from app.services.parse_pipeline import ParsePipelineService


class FakePdfReader:
    def read_text(self, _pdf_path: Path) -> str:
        return "RAW TEXT"


class FakeTextCleaner:
    def clean(self, raw_text: str) -> str:
        assert raw_text == "RAW TEXT"
        return "CLEANED TEXT"


class FakeSectionFinder:
    def find_relevant_sections(self, cleaned_text: str) -> list[str]:
        assert cleaned_text == "CLEANED TEXT"
        return ["SECAO A"]


class FakeDisciplineParser:
    def parse(self, sections: list[str]) -> list[Discipline]:
        assert sections == ["SECAO A"]
        return [Discipline(nome="Português", assuntos=[])]


class FakeSubjectParser:
    def parse(self, sections: list[str], disciplinas: list[Discipline]) -> list[Discipline]:
        assert sections == ["SECAO A"]
        assert disciplinas[0].nome == "Português"
        return [Discipline(nome="Português", assuntos=["Ortografia", "Crase"])]


class FakeJsonBuilder:
    def build(self, disciplinas: list[Discipline]) -> dict:
        assert disciplinas[0].assuntos == ["Ortografia", "Crase"]
        return {"disciplinas": [{"nome": "Português", "assuntos": ["Ortografia", "Crase"]}]}


def test_run_executes_pipeline_in_expected_order(tmp_path: Path) -> None:
    pipeline = ParsePipelineService(
        pdf_reader=FakePdfReader(),
        text_cleaner=FakeTextCleaner(),
        section_finder=FakeSectionFinder(),
        discipline_parser=FakeDisciplineParser(),
        subject_parser=FakeSubjectParser(),
        json_builder=FakeJsonBuilder(),
    )

    pdf_path = tmp_path / "input.pdf"
    pdf_path.write_bytes(b"stub")

    result = pipeline.run(pdf_path)

    assert result == {
        "disciplinas": [
            {
                "nome": "Português",
                "assuntos": ["Ortografia", "Crase"],
            }
        ]
    }
