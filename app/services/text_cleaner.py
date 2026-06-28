import re
from collections import Counter


class TextCleanerService:
    """Serviço para normalização de texto extraído de PDFs."""

    _MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
    _MULTI_BLANK_LINES_RE = re.compile(r"\n{3,}")
    _PAGE_NUMBER_RE = re.compile(
        r"^(p[aá]gina\s+\d+(\s+de\s+\d+)?|\d+\s*/\s*\d+)$",
        re.IGNORECASE,
    )
    _LIST_ITEM_RE = re.compile(r"^(\d+[.)]|[a-z][.)]|[-*•])\s+")

    def clean(self, raw_text: str) -> str:
        """Aplica o pipeline de limpeza e retorna somente conteúdo útil."""
        if not raw_text or not raw_text.strip():
            return ""

        normalized = self._normalize_line_endings(raw_text)
        normalized = self._remove_duplicate_spaces(normalized)

        lines = self._to_lines(normalized)
        lines = self._strip_lines(lines)
        lines = self._remove_page_number_lines(lines)
        lines = self._remove_repeated_header_footer_lines(lines)
        lines = self._fix_hyphenated_breaks(lines)
        lines = self._fix_unnecessary_line_breaks(lines)

        cleaned = "\n".join(lines)
        cleaned = self._collapse_multiple_blank_lines(cleaned)
        return cleaned.strip()

    def _normalize_line_endings(self, text: str) -> str:
        """Converte diferentes padrões de quebra de linha para '\n'."""
        return text.replace("\r\n", "\n").replace("\r", "\n")

    def _remove_duplicate_spaces(self, text: str) -> str:
        """Remove múltiplos espaços/tabs consecutivos."""
        return self._MULTI_SPACE_RE.sub(" ", text)

    def _to_lines(self, text: str) -> list[str]:
        """Quebra o texto em linhas para processamento incremental."""
        return text.split("\n")

    def _strip_lines(self, lines: list[str]) -> list[str]:
        """Remove espaços laterais de cada linha."""
        return [line.strip() for line in lines]

    def _remove_page_number_lines(self, lines: list[str]) -> list[str]:
        """Remove linhas típicas de paginação em rodapés."""
        return [line for line in lines if not self._PAGE_NUMBER_RE.match(line)]

    def _remove_repeated_header_footer_lines(self, lines: list[str]) -> list[str]:
        """Remove linhas curtas repetidas, comuns em cabeçalhos/rodapés.

        Heurística:
        - linha curta (até 90 chars)
        - aparece ao menos 3 vezes no documento
        - contém texto alfabético
        """
        normalized_lines = [line for line in lines if line]
        counts = Counter(normalized_lines)

        repeated_candidates = {
            line
            for line, count in counts.items()
            if count >= 3
            and len(line) <= 90
            and self._contains_letters(line)
            and not self._looks_like_section_title(line)
        }

        return [line for line in lines if line not in repeated_candidates]

    def _fix_hyphenated_breaks(self, lines: list[str]) -> list[str]:
        """Une palavras quebradas por hífen no fim da linha."""
        fixed_lines: list[str] = []
        index = 0

        while index < len(lines):
            current = lines[index]

            if (
                current.endswith("-")
                and index + 1 < len(lines)
                and lines[index + 1]
                and lines[index + 1][0].islower()
            ):
                merged = f"{current[:-1]}{lines[index + 1]}"
                fixed_lines.append(merged)
                index += 2
                continue

            fixed_lines.append(current)
            index += 1

        return fixed_lines

    def _fix_unnecessary_line_breaks(self, lines: list[str]) -> list[str]:
        """Une linhas quebradas indevidamente preservando itens/listas."""
        if not lines:
            return lines

        merged_lines: list[str] = []

        for line in lines:
            if not line:
                merged_lines.append("")
                continue

            if not merged_lines or not merged_lines[-1]:
                merged_lines.append(line)
                continue

            previous = merged_lines[-1]
            if self._should_merge_lines(previous, line):
                merged_lines[-1] = f"{previous} {line}".strip()
            else:
                merged_lines.append(line)

        return merged_lines

    def _should_merge_lines(self, previous_line: str, current_line: str) -> bool:
        """Define se a linha atual deve continuar a linha anterior."""
        if self._ends_with_sentence_boundary(previous_line):
            return False

        if self._looks_like_heading_candidate(previous_line):
            return False

        if self._looks_like_heading_candidate(current_line):
            return False

        if self._looks_like_list_item(current_line):
            return False

        if self._looks_like_section_title(current_line):
            return False

        return True

    def _collapse_multiple_blank_lines(self, text: str) -> str:
        """Reduz blocos de linhas vazias para, no máximo, uma linha em branco."""
        return self._MULTI_BLANK_LINES_RE.sub("\n\n", text)

    def _ends_with_sentence_boundary(self, line: str) -> bool:
        return line.endswith((".", ":", ";", "?", "!", ")"))

    def _looks_like_list_item(self, line: str) -> bool:
        return bool(self._LIST_ITEM_RE.match(line))

    def _looks_like_section_title(self, line: str) -> bool:
        is_short = len(line) <= 120
        has_letters = self._contains_letters(line)
        is_mostly_upper = line.upper() == line and line.lower() != line
        return is_short and has_letters and is_mostly_upper

    def _looks_like_heading_candidate(self, line: str) -> bool:
        """Heurística para preservar títulos de seção/disciplina em linha própria."""
        if not line or not self._contains_letters(line):
            return False

        if len(line) > 80:
            return False

        words = line.split()
        if len(words) > 8:
            return False

        if self._looks_like_list_item(line):
            return False

        if any(marker in line for marker in (";", ".", "?", "!")):
            return False

        if self._looks_like_section_title(line):
            return True

        capitalized_words = sum(1 for word in words if word[:1].isupper())
        return capitalized_words >= max(1, len(words) - 1)

    def _contains_letters(self, text: str) -> bool:
        return any(char.isalpha() for char in text)
