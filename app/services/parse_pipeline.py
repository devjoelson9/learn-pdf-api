from pathlib import Path

from app.services.discipline_parser import DisciplineParserService
from app.services.json_builder import JsonBuilderService
from app.services.pdf_reader import PdfReaderService
from app.services.section_finder import SectionFinderService
from app.services.subject_parser import SubjectParserService
from app.services.text_cleaner import TextCleanerService


class ParsePipelineService:
    """Orquestra o pipeline completo de parsing do edital."""

    def __init__(
        self,
        pdf_reader: PdfReaderService | None = None,
        text_cleaner: TextCleanerService | None = None,
        section_finder: SectionFinderService | None = None,
        discipline_parser: DisciplineParserService | None = None,
        subject_parser: SubjectParserService | None = None,
        json_builder: JsonBuilderService | None = None,
    ) -> None:
        self._pdf_reader = pdf_reader or PdfReaderService()
        self._text_cleaner = text_cleaner or TextCleanerService()
        self._section_finder = section_finder or SectionFinderService()
        self._discipline_parser = discipline_parser or DisciplineParserService()
        self._subject_parser = subject_parser or SubjectParserService(self._discipline_parser)
        self._json_builder = json_builder or JsonBuilderService()

    def run(self, pdf_path: Path) -> dict:
        raw_text = self._pdf_reader.read_text(pdf_path)
        cleaned_text = self._text_cleaner.clean(raw_text)
        sections = self._section_finder.find_relevant_sections(cleaned_text)
        disciplinas = self._discipline_parser.parse(sections)
        disciplinas = self._subject_parser.parse(sections, disciplinas)
        return self._json_builder.build(disciplinas)
