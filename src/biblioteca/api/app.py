import os

from fastapi import FastAPI

from biblioteca.api.container import Container, montar_container
from biblioteca.api.erros import tratar_erro_de_negocio
from biblioteca.api.observabilidade import instalar_observabilidade
from biblioteca.api.rotas import router
from biblioteca.domain.errors import BibliotecaError


def criar_app(container: Container | None = None) -> FastAPI:
    app = FastAPI(title="BibliotecaOn")
    app.state.container = container or montar_container(
        os.getenv("BIBLIOTECA_DB", "biblioteca.db"),
        os.getenv("BIBLIOTECA_CANAL", "email"),
    )
    app.add_exception_handler(BibliotecaError, tratar_erro_de_negocio)
    app.include_router(router)
    instalar_observabilidade(app)
    return app
