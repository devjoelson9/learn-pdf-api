from fastapi import FastAPI

from app.api.edital import router as edital_router

app = FastAPI(
    title="Edital Parser API",
    version="0.1.0",
    description="API REST para extração de disciplinas e assuntos de editais em PDF.",
)

app.include_router(edital_router, prefix="/api")


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    return {"status": "ok"}
