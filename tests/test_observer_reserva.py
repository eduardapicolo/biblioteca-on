from datetime import date

import pytest

from biblioteca.application.eventos import (
    ObservadorDeDevolucao,
    PublicadorDeEventosSimples,
)
from biblioteca.application.notificador_de_reserva import NotificadorDeReserva
from biblioteca.application.reserva_service import ReservaService
from biblioteca.domain.errors import LivroDisponivelError, LivroNaoEncontradoError
from biblioteca.domain.events import LivroDevolvido
from biblioteca.domain.models import Emprestimo, Livro, Membro, PerfilMembro, Reserva
from tests.fakes import (
    CriadorEspiao,
    EmprestimosFake,
    LivrosFake,
    MembrosFake,
    ReservasFake,
)


class ObservadorQuebrado(ObservadorDeDevolucao):
    def atualizar(self, evento: LivroDevolvido) -> None:
        raise RuntimeError("falha simulada")


def _montar_cenario_com_reserva_de_bruno(primeiro_observador=None):
    membros = MembrosFake([Membro(2, "Bruno", PerfilMembro.ALUNO)])
    reservas = ReservasFake()
    reservas.salvar(Reserva(1, livro_id=1, membro_id=2))

    criador = CriadorEspiao()
    publicador = PublicadorDeEventosSimples()
    if primeiro_observador is not None:
        publicador.inscrever(primeiro_observador)
    publicador.inscrever(NotificadorDeReserva(reservas, membros, criador))
    return publicador, reservas, criador


def test_devolucao_notifica_o_primeiro_da_fila_e_remove_a_reserva():
    publicador, reservas, criador = _montar_cenario_com_reserva_de_bruno()

    publicador.publicar(LivroDevolvido(livro_id=1))

    destinatario, mensagem = criador.espiao.enviadas[0]
    assert destinatario == "Bruno"
    assert "disponível" in mensagem
    assert reservas.primeira_da_fila(1) is None


def test_devolucao_sem_reserva_nao_notifica_ninguem():
    publicador, _, criador = _montar_cenario_com_reserva_de_bruno()

    publicador.publicar(LivroDevolvido(livro_id=99))

    assert criador.espiao.enviadas == []


def test_falha_de_um_observador_nao_impede_os_demais():
    publicador, _, criador = _montar_cenario_com_reserva_de_bruno(
        primeiro_observador=ObservadorQuebrado()
    )

    publicador.publicar(LivroDevolvido(livro_id=1))

    assert len(criador.espiao.enviadas) == 1


@pytest.fixture
def reserva_service() -> ReservaService:
    livros = LivrosFake([Livro(1, "Clean Code", "Robert C. Martin")])
    membros = MembrosFake([Membro(1, "Ana", PerfilMembro.ALUNO)])
    emprestimos = EmprestimosFake()
    emprestimos.salvar(Emprestimo(1, 1, 1, date(2026, 11, 27), date(2026, 12, 11)))
    return ReservaService(livros, membros, emprestimos, ReservasFake())


def test_reserva_de_livro_emprestado_entra_na_fila(reserva_service):
    reserva = reserva_service.reservar(livro_id=1, membro_id=1)

    assert reserva.livro_id == 1


def test_nao_reserva_livro_inexistente(reserva_service):
    with pytest.raises(LivroNaoEncontradoError):
        reserva_service.reservar(livro_id=42, membro_id=1)


def test_nao_reserva_livro_disponivel():
    livros = LivrosFake([Livro(1, "Clean Code", "Robert C. Martin")])
    membros = MembrosFake([Membro(1, "Ana", PerfilMembro.ALUNO)])
    servico = ReservaService(livros, membros, EmprestimosFake(), ReservasFake())

    with pytest.raises(LivroDisponivelError):
        servico.reservar(livro_id=1, membro_id=1)
