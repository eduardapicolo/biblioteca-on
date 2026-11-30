import logging
import os
import sqlite3
import time
from collections import Counter

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import JSONResponse

from biblioteca.infrastructure.logging_config import configurar_logs

logger = logging.getLogger("biblioteca.http")
router = APIRouter()


class Metricas:
    """Contadores simples, em memória, expostos em /metrics."""

    def __init__(self) -> None:
        self.total = 0
        self.por_status: Counter[int] = Counter()
        self.duracao_total_ms = 0.0

    def registrar(self, status: int, duracao_ms: float) -> None:
        self.total += 1
        self.por_status[status] += 1
        self.duracao_total_ms += duracao_ms

    def resumo(self) -> dict[str, object]:
        media = self.duracao_total_ms / self.total if self.total else 0.0
        return {
            "total_requisicoes": self.total,
            "por_status": {str(s): n for s, n in self.por_status.items()},
            "duracao_media_ms": round(media, 2),
        }


async def registrar_requisicao(request: Request, call_next):
    inicio = time.perf_counter()
    resposta = await call_next(request)
    duracao_ms = round((time.perf_counter() - inicio) * 1000, 2)
    logger.info(
        "requisicao",
        extra={
            "metodo": request.method,
            "caminho": request.url.path,
            "status": resposta.status_code,
            "duracao_ms": duracao_ms,
        },
    )
    request.app.state.metricas.registrar(resposta.status_code, duracao_ms)
    return resposta


@router.get("/health")
def health(request: Request) -> JSONResponse:
    banco = request.app.state.container.banco
    try:
        banco.consultar("SELECT 1")
    except sqlite3.Error:
        logger.exception("health check falhou")
        corpo = {"status": "indisponivel", "banco": "falha"}
        return JSONResponse(status_code=503, content=corpo)
    return JSONResponse(content={"status": "ok", "banco": "ok"})


@router.get("/metrics")
def metrics(request: Request) -> dict[str, object]:
    return request.app.state.metricas.resumo()


def instalar_observabilidade(app: FastAPI) -> None:
    """Liga logs JSON, métricas por requisição, /health e /metrics ao app."""
    configurar_logs(os.getenv("BIBLIOTECA_LOG_NIVEL", "INFO"))
    app.state.metricas = Metricas()
    app.middleware("http")(registrar_requisicao)
    app.include_router(router)
