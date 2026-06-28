import re


class SectionFinderService:
    """Localiza automaticamente a seção de conteúdo programático do edital."""

    _START_TITLE_PATTERNS = [
        r"conte[uú]do\s+program[aá]tico",
        r"programa",
        r"conhecimentos\s+b[aá]sicos",
        r"conhecimentos\s+espec[ií]ficos",
        r"disciplinas",
        r"conte[uú]do\s+das\s+provas",
    ]

    _END_TITLE_PATTERNS = [
        r"cronograma",
        r"anexo\s+[ivxlcdm0-9]+",
        r"disposi[cç][oõ]es\s+finais",
        r"resultado\s+(final|preliminar)",
        r"inscri[cç][aã]o",
        r"provas?\s+e\s+t[ií]tulos",
        r"avalia[cç][aã]o\s+de\s+t[ií]tulos",
        r"classifica[cç][aã]o",
        r"recursos?",
        r"homologa[cç][aã]o",
        r"validade\s+do\s+concurso",
    ]

    _SECTION_ENUMERATION_RE = re.compile(
        r"^(\d+(\.\d+)*[.)-]?\s+|[ivxlcdm]+[.)-]\s+)",
        re.IGNORECASE,
    )

    def find_relevant_sections(self, cleaned_text: str) -> list[str]:
        """Retorna a parte do texto referente ao conteúdo programático.

        A função devolve uma lista para manter compatibilidade com o contrato
        atual do serviço. Quando localizada, a lista terá um único bloco.
        """
        if not cleaned_text or not cleaned_text.strip():
            return []

        lines = self._prepare_lines(cleaned_text)
        if not lines:
            return []

        start_index = self._find_best_start_index(lines)
        if start_index is None:
            return [cleaned_text.strip()]

        end_index = self._find_end_index(lines, start_index)
        selected = lines[start_index:end_index]

        section_text = "\n".join(selected).strip()
        return [section_text] if section_text else []

    def _prepare_lines(self, text: str) -> list[str]:
        lines = [line.strip() for line in text.split("\n")]
        return lines

    def _find_best_start_index(self, lines: list[str]) -> int | None:
        candidates = self._collect_start_candidates(lines)
        if not candidates:
            return None

        scored_candidates = [
            (self._score_start_candidate(lines, index), index) for index in candidates
        ]
        scored_candidates.sort(reverse=True)
        return scored_candidates[0][1]

    def _collect_start_candidates(self, lines: list[str]) -> list[int]:
        candidates: list[int] = []
        for index, line in enumerate(lines):
            if self._is_start_title_line(line):
                candidates.append(index)
        return candidates

    def _score_start_candidate(self, lines: list[str], index: int) -> int:
        """Pontua candidatos de início usando contexto textual próximo."""
        line = lines[index]
        score = 0

        lowered = line.casefold()
        if "conte" in lowered and "program" in lowered:
            score += 10
        if "conhecimentos" in lowered:
            score += 6
        if "disciplina" in lowered:
            score += 6

        window_start = index + 1
        window_end = min(index + 14, len(lines))
        next_lines = lines[window_start:window_end]

        informative_lines = [ln for ln in next_lines if ln]
        if len(informative_lines) >= 3:
            score += 3

        evidence_count = 0
        for next_line in informative_lines[:8]:
            if self._looks_like_program_content(next_line):
                evidence_count += 1
        score += min(evidence_count, 5)

        if index < len(lines) // 2:
            score += 2

        return score

    def _find_end_index(self, lines: list[str], start_index: int) -> int:
        for index in range(start_index + 1, len(lines)):
            line = lines[index]
            if self._is_end_title_line(line):
                return index
        return len(lines)

    def _is_start_title_line(self, line: str) -> bool:
        normalized = self._normalize_title_candidate(line)
        if not normalized:
            return False

        for pattern in self._START_TITLE_PATTERNS:
            if re.search(rf"\b{pattern}\b", normalized, flags=re.IGNORECASE):
                return True
        return False

    def _is_end_title_line(self, line: str) -> bool:
        normalized = self._normalize_title_candidate(line)
        if not normalized:
            return False

        if len(normalized) > 120:
            return False

        for pattern in self._END_TITLE_PATTERNS:
            if re.search(rf"\b{pattern}\b", normalized, flags=re.IGNORECASE):
                return True
        return False

    def _normalize_title_candidate(self, line: str) -> str:
        line = line.strip()
        line = re.sub(r"^\s*(\d+(\.\d+)*[.)-]?|[ivxlcdm]+[.)-])\s+", "", line, flags=re.IGNORECASE)
        line = re.sub(r"\s+", " ", line)
        return line

    def _looks_like_program_content(self, line: str) -> bool:
        if len(line) < 3:
            return False

        if self._SECTION_ENUMERATION_RE.match(line):
            return True

        lowered = line.casefold()
        signals = (
            "noções",
            "conhecimentos",
            "tópicos",
            "assuntos",
            "conteúdo",
            "matéria",
            ":",
            ";",
        )
        return any(signal in lowered for signal in signals)
