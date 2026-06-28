from app.models.schemas import Discipline, ParsedDocument


class JsonBuilderService:
    """Monta o JSON final com disciplinas e assuntos normalizados."""

    def build(self, disciplinas: list[Discipline]) -> dict:
        """Retorna o payload JSON no formato:

        {
            "disciplinas": [
                {"nome": "...", "assuntos": ["...", "..."]}
            ]
        }
        """
        normalized = self._normalize_disciplines(disciplinas)
        document = ParsedDocument(disciplinas=normalized)
        return document.model_dump(mode="json")

    def _normalize_disciplines(self, disciplinas: list[Discipline]) -> list[Discipline]:
        normalized: list[Discipline] = []

        for disciplina in disciplinas:
            nome = self._clean_text(disciplina.nome)
            if not nome:
                continue

            assuntos = self._clean_and_dedupe_topics(disciplina.assuntos)
            normalized.append(Discipline(nome=nome, assuntos=assuntos))

        return normalized

    def _clean_and_dedupe_topics(self, assuntos: list[str]) -> list[str]:
        cleaned: list[str] = []
        seen: set[str] = set()

        for assunto in assuntos:
            value = self._clean_text(assunto)
            if not value:
                continue

            key = value.casefold()
            if key in seen:
                continue

            seen.add(key)
            cleaned.append(value)

        return cleaned

    def _clean_text(self, value: str) -> str:
        return " ".join(value.split()).strip()
