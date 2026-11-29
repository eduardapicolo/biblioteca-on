from biblioteca.application.eventos import ObservadorDeDevolucao
from biblioteca.application.notificacao import CriadorDeNotificador
from biblioteca.application.ports import MembroRepository, ReservaRepository
from biblioteca.domain.events import LivroDevolvido


def _montar_mensagem(nome: str, livro_id: int) -> str:
    return f"Olá, {nome}! O livro {livro_id} que você reservou já está disponível."


class NotificadorDeReserva(ObservadorDeDevolucao):
    """Quando um livro volta, avisa o primeiro da fila e tira a reserva da fila."""

    def __init__(
        self,
        reservas: ReservaRepository,
        membros: MembroRepository,
        criador: CriadorDeNotificador,
    ) -> None:
        self._reservas = reservas
        self._membros = membros
        self._criador = criador

    def atualizar(self, evento: LivroDevolvido) -> None:
        reserva = self._reservas.primeira_da_fila(evento.livro_id)
        if reserva is None:
            return
        membro = self._membros.obter(reserva.membro_id)
        if membro is not None:
            mensagem = _montar_mensagem(membro.nome, evento.livro_id)
            self._criador.notificar(membro.nome, mensagem)
        self._reservas.remover(reserva.id)
