from pydantic import BaseModel, Field


class Discipline(BaseModel):
    nome: str = Field(..., description="Nome da disciplina")
    assuntos: list[str] = Field(default_factory=list, description="Lista de assuntos")


class ParsedDocument(BaseModel):
    disciplinas: list[Discipline] = Field(default_factory=list)


class ExtractionResponse(BaseModel):
    arquivo: str = Field(..., description="Nome do arquivo processado")
    total_disciplinas: int = Field(..., ge=0)
    disciplinas: list[Discipline] = Field(default_factory=list)


class ParseEditalResponse(BaseModel):
    success: bool = Field(..., description="Indica se o parsing foi concluído com sucesso")
    disciplinas: list[Discipline] = Field(default_factory=list)
