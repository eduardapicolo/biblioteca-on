from dataclasses import dataclass

from biblioteca.application.cadastro_service import CadastroService
from biblioteca.application.calculadora_multa import CalculadoraDeMulta
from biblioteca.application.devolucao_service import DevolucaoService
from biblioteca.application.emprestimo_service import EmprestimoService
from biblioteca.application.eventos import PublicadorDeEventosSimples
from biblioteca.application.notificador_de_reserva import NotificadorDeReserva
from biblioteca.application.reserva_service import ReservaService
from biblioteca.domain.multa import PoliticaMultaPorPerfil
from biblioteca.infrastructure.notificadores import criador_por_canal
from biblioteca.infrastructure.sqlite import (
    BancoSqlite,
    EmprestimosSqlite,
    LivrosSqlite,
    MembrosSqlite,
    ReservasSqlite,
)


@dataclass(frozen=True)
class Container:
    """Os serviços prontos para uso, já ligados às suas dependências."""

    cadastro: CadastroService
    emprestimos: EmprestimoService

    devolucoes: DevolucaoService
    reservas: ReservaService
    banco: BancoSqlite


def montar_container(caminho_banco: str, canal_notificacao: str) -> Container:
    """Raiz de composição: único lugar que conhece as implementações concretas."""
    banco = BancoSqlite(caminho_banco)
    livros = LivrosSqlite(banco)
    membros = MembrosSqlite(banco)
    emprestimos = EmprestimosSqlite(banco)
    reservas = ReservasSqlite(banco)

    publicador = PublicadorDeEventosSimples()
    criador = criador_por_canal(canal_notificacao)
    publicador.inscrever(NotificadorDeReserva(reservas, membros, criador))

    multas = CalculadoraDeMulta(membros, PoliticaMultaPorPerfil())
    return Container(
        cadastro=CadastroService(livros, membros),
        emprestimos=EmprestimoService(livros, membros, emprestimos),
        devolucoes=DevolucaoService(emprestimos, multas, publicador),
        reservas=ReservaService(livros, membros, emprestimos, reservas),
        banco=banco,
    )
