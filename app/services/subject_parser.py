import re

from app.models.schemas import Discipline
from app.services.discipline_parser import DisciplineParserService


class SubjectParserService:
    """Extrai assuntos para cada disciplina a partir da seção programática."""

    _ENUMERATION_SPLIT_RE = re.compile(
        r"(?:(?<=^)|(?<=\s))(?:\d+|[ivxlcdm]+|[a-z])[.)-]\s+",
        re.IGNORECASE,
    )
    _TOPIC_SPLITTER_RE = re.compile(r"\s*[;•]+\s*|\s+-\s+|\.\s+")
    _LEADING_BULLET_RE = re.compile(
        r"^\s*(?:[•\-*]\s+|(?:\d+|[ivxlcdm]+|[a-z])[.)-]\s+)",
        re.IGNORECASE,
    )
    _MULTI_SPACE_RE = re.compile(r"\s{2,}")

    def __init__(self, discipline_parser: DisciplineParserService | None = None) -> None:
        self._discipline_parser = discipline_parser or DisciplineParserService()

    def parse(self, sections: list[str], disciplinas: list[Discipline]) -> list[Discipline]:
        """Enriquece disciplinas com seus assuntos, sem duplicatas."""
        if not sections or not disciplinas:
            return disciplinas

        by_key: dict[str, Discipline] = {
            self._normalize_key(item.nome): Discipline(nome=item.nome, assuntos=list(item.assuntos))
            for item in disciplinas
        }

        for section in sections:
            self._parse_section_topics(section, by_key)

        return list(by_key.values())

    def _parse_section_topics(self, section: str, by_key: dict[str, Discipline]) -> None:
        if not section or not section.strip():
            return

        lines = [line.strip() for line in section.split("\n") if line.strip()]
        current_key: str | None = None
        topic_buffer: list[str] = []

        for line in lines:
            heading, inline_topics = self._extract_heading_and_inline_topics(line)

            if heading:
                self._flush_topics(current_key, topic_buffer, by_key)
                heading_key = self._normalize_key(heading)
                current_key = heading_key if heading_key in by_key else None
                topic_buffer = [inline_topics] if inline_topics else []
                continue

            if current_key:
                topic_buffer.append(line)

        self._flush_topics(current_key, topic_buffer, by_key)

    def _extract_heading_and_inline_topics(self, line: str) -> tuple[str | None, str | None]:
        heading = self._discipline_parser.extract_heading(line)
        if not heading:
            return None, None

        if ":" in line:
            inline_topics = line.split(":", 1)[1].strip()
            return heading, inline_topics if inline_topics else None

        return heading, None

    def _flush_topics(
        self,
        discipline_key: str | None,
        topic_buffer: list[str],
        by_key: dict[str, Discipline],
    ) -> None:
        if not discipline_key or discipline_key not in by_key:
            return

        topics = self._extract_topics(topic_buffer)
        if not topics:
            return

        current = by_key[discipline_key].assuntos
        by_key[discipline_key].assuntos = self._merge_unique(current, topics)

    def _extract_topics(self, lines: list[str]) -> list[str]:
        if not lines:
            return []

        block = "\n".join(lines).replace("\r\n", "\n").replace("\r", "\n")
        block = self._ENUMERATION_SPLIT_RE.sub("\n", block)

        raw_parts: list[str] = []
        for line in block.split("\n"):
            cleaned_line = self._normalize_topic_line(line)
            if not cleaned_line:
                continue
            raw_parts.extend(self._TOPIC_SPLITTER_RE.split(cleaned_line))

        cleaned: list[str] = []
        seen: set[str] = set()

        for part in raw_parts:
            topic = self._normalize_topic(part)
            if not topic:
                continue

            key = self._normalize_key(topic)
            if key in seen:
                continue

            seen.add(key)
            cleaned.append(topic)

        return cleaned

    def _normalize_topic_line(self, line: str) -> str:
        line = self._LEADING_BULLET_RE.sub("", line)
        line = self._MULTI_SPACE_RE.sub(" ", line)
        return line.strip()

    def _normalize_topic(self, text: str) -> str:
        text = self._LEADING_BULLET_RE.sub("", text)
        text = text.strip(" \t\n\r.:;,-–—•")
        text = self._MULTI_SPACE_RE.sub(" ", text)

        if not text:
            return ""
        if len(text) < 2:
            return ""
        if not any(char.isalpha() for char in text):
            return ""

        return text

    def _merge_unique(self, current: list[str], new_items: list[str]) -> list[str]:
        merged = list(current)
        seen = {self._normalize_key(item) for item in current}

        for item in new_items:
            key = self._normalize_key(item)
            if key in seen:
                continue
            seen.add(key)
            merged.append(item)

        return merged

    def _normalize_key(self, text: str) -> str:
        text = text.casefold()
        replacements = {
            "á": "a",
            "à": "a",
            "â": "a",
            "ã": "a",
            "é": "e",
            "ê": "e",
            "í": "i",
            "ó": "o",
            "ô": "o",
            "õ": "o",
            "ú": "u",
            "ç": "c",
        }
        for source, target in replacements.items():
            text = text.replace(source, target)

        return self._MULTI_SPACE_RE.sub(" ", text).strip()
