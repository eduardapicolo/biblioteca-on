from datetime import date, timedelta
from decimal import Decimal

import pytest

from biblioteca.application.calculadora_multa import CalculadoraDeMulta
from biblioteca.application.devolucao_service import DevolucaoService
from biblioteca.application.emprestimo_service import EmprestimoService
from biblioteca.domain.errors import (
    EmprestimoJaDevolvidoError,
    LivroIndisponivelError,
)
from biblioteca.domain.events import LivroDevolvido
from biblioteca.domain.models import Livro, Membro, PerfilMembro
from tests.fakes import (
    EmprestimosFake,
    LivrosFake,
    MembrosFake,
    PoliticaFake,
    PublicadorFake,
)

HOJE = date(2026, 11, 27)


@pytest.fixture
def emprestimos() -> EmprestimosFake:
    return EmprestimosFake()


@pytest.fixture
def publicador() -> PublicadorFake:
    return PublicadorFake()


@pytest.fixture
def emprestimo_service(emprestimos: EmprestimosFake) -> EmprestimoService:
    livros = LivrosFake([Livro(1, "Clean Code", "Robert C. Martin")])
    membros = MembrosFake([Membro(1, "Ana", PerfilMembro.ALUNO)])
    return EmprestimoService(livros, membros, emprestimos)


@pytest.fixture
def devolucao_service(
    emprestimos: EmprestimosFake, publicador: PublicadorFake
) -> DevolucaoService:
    membros = MembrosFake([Membro(1, "Ana", PerfilMembro.ALUNO)])
    multas = CalculadoraDeMulta(membros, PoliticaFake())
    return DevolucaoService(emprestimos, multas, publicador)


def test_emprestar_define_prazo_de_14_dias(emprestimo_service):
    emprestimo = emprestimo_service.emprestar(1, 1, HOJE)

    assert emprestimo.data_prevista == HOJE + timedelta(days=14)


def test_nao_empresta_livro_ja_emprestado(emprestimo_service):
    emprestimo_service.emprestar(1, 1, HOJE)

    with pytest.raises(LivroIndisponivelError):
        emprestimo_service.emprestar(1, 1, HOJE)


def test_devolver_no_prazo_nao_cobra_multa_e_publica_evento(
    emprestimo_service, devolucao_service, publicador
):
    emprestimo = emprestimo_service.emprestar(1, 1, HOJE)

    devolvido = devolucao_service.devolver(emprestimo.id, HOJE + timedelta(days=5))

    assert devolvido.multa == Decimal("0")
    assert publicador.eventos == [LivroDevolvido(livro_id=1)]


def test_devolver_com_atraso_cobra_multa(emprestimo_service, devolucao_service):
    emprestimo = emprestimo_service.emprestar(1, 1, HOJE)

    devolvido = devolucao_service.devolver(emprestimo.id, HOJE + timedelta(days=17))

    assert devolvido.multa == Decimal("3.00")


def test_nao_devolve_duas_vezes(emprestimo_service, devolucao_service):
    emprestimo = emprestimo_service.emprestar(1, 1, HOJE)
    devolucao_service.devolver(emprestimo.id, HOJE)

    with pytest.raises(EmprestimoJaDevolvidoError):
        devolucao_service.devolver(emprestimo.id, HOJE)
