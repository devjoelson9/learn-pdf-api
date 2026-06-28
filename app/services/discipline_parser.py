import re

from app.models.schemas import Discipline


class DisciplineParserService:
    """Extrai nomes de disciplinas da seção de conteúdo programático."""

    _PREFIX_RE = re.compile(
        r"^\s*(?:\d+(?:\.\d+)*[.)-]?|[ivxlcdm]+[.)-]|[a-z][.)-])\s+",
        re.IGNORECASE,
    )
    _TRAILING_RE = re.compile(r"\s*(?:[:\-–—])\s*$")
    _MULTI_SPACE_RE = re.compile(r"\s{2,}")
    _ONLY_SYMBOLS_RE = re.compile(r"^[^\wÀ-ÿ]+$")
    _SENTENCE_MARKER_RE = re.compile(
        r"\b(deve|ser|ser[aá]o|conforme|inclui|incluem|abrange|abrangem)\b",
        re.IGNORECASE,
    )
    _NON_DISCIPLINE_KEYWORDS = {
        "conteudo programatico",
        "conteudo das provas",
        "programa",
        "conhecimentos basicos",
        "conhecimentos especificos",
        "disciplinas",
        "assuntos",
    }

    def parse(self, sections: list[str]) -> list[Discipline]:
        """Retorna lista única de disciplinas detectadas na(s) seção(ões)."""
        detected: list[Discipline] = []
        seen: set[str] = set()

        for section in sections:
            if not section or not section.strip():
                continue

            for raw_line in self._split_lines(section):
                name = self.extract_heading(raw_line)
                if not name:
                    continue

                key = self._normalize_key(name)
                if key in seen:
                    continue

                seen.add(key)
                detected.append(Discipline(nome=name, assuntos=[]))

        return detected

    def _split_lines(self, text: str) -> list[str]:
        return [line.strip() for line in text.split("\n") if line.strip()]

    def extract_heading(self, raw_line: str) -> str | None:
        """Detecta e devolve o nome da disciplina em uma linha de cabeçalho."""
        inline_name = self._extract_inline_heading_name(raw_line)
        if inline_name:
            return inline_name

        return self._extract_candidate_name(raw_line)

    def _extract_inline_heading_name(self, raw_line: str) -> str | None:
        if ":" not in raw_line:
            return None

        left_side = raw_line.split(":", 1)[0].strip()
        return self._extract_candidate_name(left_side)

    def _extract_candidate_name(self, raw_line: str) -> str | None:
        """Extrai o nome da disciplina a partir de uma linha bruta."""
        normalized = self._normalize_line(raw_line)
        if not normalized:
            return None

        if self._looks_like_non_discipline(normalized):
            return None

        if not self._is_discipline_like_line(normalized):
            return None

        return self._format_display_name(normalized)

    def _normalize_line(self, line: str) -> str:
        line = self._PREFIX_RE.sub("", line)
        line = self._TRAILING_RE.sub("", line)
        line = self._MULTI_SPACE_RE.sub(" ", line)
        return line.strip(" \t\n\r-–—")

    def _looks_like_non_discipline(self, line: str) -> bool:
        normalized_key = self._normalize_key(line)
        if normalized_key in self._NON_DISCIPLINE_KEYWORDS:
            return True

        if len(line) < 3 or len(line) > 120:
            return True

        if self._ONLY_SYMBOLS_RE.match(line):
            return True

        return False

    def _is_discipline_like_line(self, line: str) -> bool:
        """Heurísticas para reconhecer nomes de disciplina em formatos comuns."""
        if not self._has_letters(line):
            return False

        words = line.split()
        if len(words) > 8:
            return False

        if self._looks_like_sentence(line):
            return False

        if self._is_all_upper(line):
            return True

        if self._is_title_case(words):
            return True

        # Aceita casos mistos típicos de disciplina: "Direito Constitucional"
        capitalized_words = sum(1 for word in words if word[:1].isupper())
        return capitalized_words >= max(1, len(words) - 1)

    def _looks_like_sentence(self, line: str) -> bool:
        sentence_punctuation = (".", ";", "?", "!")
        if line.endswith(sentence_punctuation):
            return True

        return bool(self._SENTENCE_MARKER_RE.search(line))

    def _is_all_upper(self, text: str) -> bool:
        has_alpha = any(char.isalpha() for char in text)
        return has_alpha and text.upper() == text

    def _is_title_case(self, words: list[str]) -> bool:
        if not words:
            return False

        lowercase_allowed = {
            "de",
            "da",
            "do",
            "das",
            "dos",
            "e",
            "em",
            "para",
        }

        for word in words:
            cleaned = word.strip("()[]{}.,:;")
            if not cleaned:
                continue

            if cleaned.casefold() in lowercase_allowed:
                continue

            if not cleaned[0].isupper():
                return False

        return True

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

    def _format_display_name(self, name: str) -> str:
        if self._is_all_upper(name):
            return name.title()
        return name.strip()

    def _has_letters(self, text: str) -> bool:
        return any(char.isalpha() for char in text)
