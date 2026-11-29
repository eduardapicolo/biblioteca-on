from datetime import date

from biblioteca.domain.models import Emprestimo, Livro, Membro, PerfilMembro, Reserva
from biblioteca.infrastructure.memoria import (
    EmprestimosEmMemoria,
    LivrosEmMemoria,
    MembrosEmMemoria,
    ReservasEmMemoria,
)


def test_ids_sao_sequenciais():
    livros = LivrosEmMemoria()

    assert [livros.proximo_id(), livros.proximo_id()] == [1, 2]


def test_livro_salvo_pode_ser_obtido_e_listado():
    livros = LivrosEmMemoria()
    livro = Livro(livros.proximo_id(), "Clean Code", "Robert C. Martin")

    livros.salvar(livro)

    assert livros.obter(livro.id) == livro
    assert livros.listar() == [livro]


def test_membro_salvo_pode_ser_obtido():
    membros = MembrosEmMemoria()
    membro = Membro(membros.proximo_id(), "Ana", PerfilMembro.ALUNO)

    membros.salvar(membro)

    assert membros.obter(membro.id) == membro


def test_emprestimo_ativo_deixa_de_ser_ativo_apos_devolucao():
    emprestimos = EmprestimosEmMemoria()
    emprestimo = Emprestimo(1, 1, 1, date(2026, 11, 27), date(2026, 12, 11))
    emprestimos.salvar(emprestimo)
    assert emprestimos.ativo_do_livro(1) is emprestimo

    emprestimo.registrar_devolucao(date(2026, 11, 30), multa=emprestimo.multa)

    assert emprestimos.ativo_do_livro(1) is None


def test_fila_de_reservas_respeita_a_ordem_de_chegada():
    reservas = ReservasEmMemoria()
    primeira = Reserva(reservas.proximo_id(), livro_id=1, membro_id=1)
    segunda = Reserva(reservas.proximo_id(), livro_id=1, membro_id=2)
    reservas.salvar(primeira)
    reservas.salvar(segunda)

    assert reservas.primeira_da_fila(1) == primeira
    reservas.remover(primeira.id)
    assert reservas.primeira_da_fila(1) == segunda
