from fastapi import Request
from fastapi.responses import JSONResponse

from biblioteca.domain.errors import (
    BibliotecaError,
    EmprestimoJaDevolvidoError,
    EmprestimoNaoEncontradoError,
    LivroDisponivelError,
    LivroIndisponivelError,
    LivroNaoEncontradoError,
    MembroNaoEncontradoError,
)

STATUS_POR_ERRO: dict[type[BibliotecaError], int] = {
    LivroNaoEncontradoError: 404,
    MembroNaoEncontradoError: 404,
    EmprestimoNaoEncontradoError: 404,
    LivroIndisponivelError: 409,
    LivroDisponivelError: 409,
    EmprestimoJaDevolvidoError: 409,
}


async def tratar_erro_de_negocio(request: Request, erro: BibliotecaError):
    """Traduz erros de negócio em respostas HTTP claras, sem vazar detalhes internos."""
    status = STATUS_POR_ERRO.get(type(erro), 400)
    conteudo = {"erro": type(erro).__name__, "detalhe": str(erro)}
    return JSONResponse(status_code=status, content=conteudo)
