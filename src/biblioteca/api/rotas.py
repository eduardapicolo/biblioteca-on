from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Request

from biblioteca.api.container import Container
from biblioteca.api.schemas import (
    EmprestimoEntrada,
    LivroEntrada,
    MembroEntrada,
    ReservaEntrada,
)
from biblioteca.domain.models import Emprestimo, Livro, Membro, Reserva

router = APIRouter()


def obter_container(request: Request) -> Container:
    return request.app.state.container


ContainerDep = Annotated[Container, Depends(obter_container)]


@router.get("/livros")
def listar_livros(container: ContainerDep) -> list[Livro]:
    return container.cadastro.listar_livros()


@router.post("/livros", status_code=201)
def cadastrar_livro(dados: LivroEntrada, container: ContainerDep) -> Livro:
    return container.cadastro.cadastrar_livro(dados.titulo, dados.autor)


@router.get("/membros")
def listar_membros(container: ContainerDep) -> list[Membro]:
    return container.cadastro.listar_membros()


@router.post("/membros", status_code=201)
def cadastrar_membro(dados: MembroEntrada, container: ContainerDep) -> Membro:
    return container.cadastro.cadastrar_membro(dados.nome, dados.perfil)


@router.post("/emprestimos", status_code=201)
def emprestar(dados: EmprestimoEntrada, container: ContainerDep) -> Emprestimo:
    return container.emprestimos.emprestar(
        dados.livro_id, dados.membro_id, date.today()
    )


@router.post("/emprestimos/{emprestimo_id}/devolucao")
def devolver(emprestimo_id: int, container: ContainerDep) -> Emprestimo:
    return container.devolucoes.devolver(emprestimo_id, date.today())


@router.post("/reservas", status_code=201)
def reservar(dados: ReservaEntrada, container: ContainerDep) -> Reserva:
    return container.reservas.reservar(dados.livro_id, dados.membro_id)
