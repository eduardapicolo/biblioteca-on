import sqlite3
from datetime import date
from decimal import Decimal

import pytest

from biblioteca.domain.models import Emprestimo, Livro, Membro, PerfilMembro, Reserva
from biblioteca.infrastructure.sqlite import (
    BancoSqlite,
    EmprestimosSqlite,
    LivrosSqlite,
    MembrosSqlite,
    ReservasSqlite,
)


@pytest.fixture
def banco() -> BancoSqlite:
    banco = BancoSqlite(":memory:")
    livros = LivrosSqlite(banco)
    membros = MembrosSqlite(banco)
    livros.salvar(Livro(1, "Clean Code", "Robert C. Martin"))
    livros.salvar(Livro(2, "Refactoring", "Martin Fowler"))
    membros.salvar(Membro(1, "Ana", PerfilMembro.ALUNO))
    membros.salvar(Membro(2, "Bruno", PerfilMembro.PROFESSOR))
    return banco


def _emprestimo(id_: int, livro_id: int) -> Emprestimo:
    return Emprestimo(id_, livro_id, 1, date(2026, 11, 27), date(2026, 12, 11))


def test_livros_sao_listados_e_obtidos(banco):
    livros = LivrosSqlite(banco)

    assert livros.obter(1).titulo == "Clean Code"
    assert [livro.id for livro in livros.listar()] == [1, 2]
    assert livros.obter(99) is None


def test_proximo_id_continua_depois_do_maior(banco):
    assert LivrosSqlite(banco).proximo_id() == 3


def test_membro_preserva_o_perfil(banco):
    assert MembrosSqlite(banco).obter(2).perfil is PerfilMembro.PROFESSOR


def test_emprestimo_devolvido_preserva_data_e_multa(banco):
    emprestimos = EmprestimosSqlite(banco)
    emprestimo = _emprestimo(1, 1)
    emprestimos.salvar(emprestimo)
    assert emprestimos.ativo_do_livro(1).id == 1

    emprestimo.registrar_devolucao(date(2026, 12, 14), Decimal("1.50"))
    emprestimos.salvar(emprestimo)

    recuperado = emprestimos.obter(1)
    assert recuperado.data_devolucao == date(2026, 12, 14)
    assert recuperado.multa == Decimal("1.50")
    assert emprestimos.ativo_do_livro(1) is None


def test_banco_impede_dois_emprestimos_ativos_do_mesmo_livro(banco):
    emprestimos = EmprestimosSqlite(banco)
    emprestimos.salvar(_emprestimo(1, 1))

    with pytest.raises(sqlite3.IntegrityError):
        emprestimos.salvar(_emprestimo(2, 1))


def test_fila_de_reservas_respeita_a_ordem(banco):
    reservas = ReservasSqlite(banco)
    reservas.salvar(Reserva(1, livro_id=1, membro_id=2))
    reservas.salvar(Reserva(2, livro_id=1, membro_id=1))

    assert reservas.primeira_da_fila(1).membro_id == 2
    reservas.remover(1)
    assert reservas.primeira_da_fila(1).membro_id == 1
