from pathlib import Path
import tempfile

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.models.schemas import ExtractionResponse, ParseEditalResponse
from app.services.parse_pipeline import ParsePipelineService
from app.services.pdf_reader import PdfCorruptedError, PdfExtractionError

router = APIRouter(prefix="/edital", tags=["Edital"])

parse_pipeline_service = ParsePipelineService()


@router.post("/extrair", response_model=ExtractionResponse)
async def extrair_disciplinas_e_assuntos(
    arquivo_pdf: UploadFile = File(..., description="Arquivo PDF do edital"),
) -> ExtractionResponse:
    if arquivo_pdf.content_type not in {"application/pdf", "application/x-pdf"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Arquivo inválido. Envie um PDF.",
        )

    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Extração ainda não implementada.",
    )


@router.post("/parse", response_model=ParseEditalResponse)
async def parse_edital(
    arquivo_pdf: UploadFile = File(..., description="Arquivo PDF do edital"),
) -> ParseEditalResponse:
    if arquivo_pdf.content_type not in {"application/pdf", "application/x-pdf"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Arquivo inválido. Envie um PDF.",
        )

    temp_path: Path | None = None

    try:
        content = await arquivo_pdf.read()
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Arquivo PDF vazio.",
            )

        temp_path = _save_temp_pdf(content)

        payload = parse_pipeline_service.run(temp_path)

        return ParseEditalResponse(success=True, disciplinas=payload.get("disciplinas", []))

    except HTTPException:
        raise
    except PdfCorruptedError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"PDF corrompido ou inválido: {exc}",
        ) from exc
    except PdfExtractionError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao extrair texto do PDF: {exc}",
        ) from exc
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao processar edital: {exc}",
        ) from exc
    finally:
        _cleanup_temp_file(temp_path)


def _save_temp_pdf(content: bytes) -> Path:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(content)
        return Path(temp_file.name)


def _cleanup_temp_file(file_path: Path | None) -> None:
    if not file_path:
        return

    try:
        file_path.unlink(missing_ok=True)
    except OSError:
        return
