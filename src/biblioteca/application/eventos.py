import logging
from abc import ABC, abstractmethod

from biblioteca.domain.events import LivroDevolvido

logger = logging.getLogger("biblioteca.eventos")


class ObservadorDeDevolucao(ABC):
    """Observer: quer saber quando um livro é devolvido."""

    @abstractmethod
    def atualizar(self, evento: LivroDevolvido) -> None: ...


class PublicadorDeEventosSimples:
    """Sujeito do Observer: avisa todos os observadores inscritos."""

    def __init__(self) -> None:
        self._observadores: list[ObservadorDeDevolucao] = []

    def inscrever(self, observador: ObservadorDeDevolucao) -> None:
        self._observadores.append(observador)

    def publicar(self, evento: LivroDevolvido) -> None:
        for observador in self._observadores:
            self._avisar(observador, evento)

    @staticmethod
    def _avisar(observador: ObservadorDeDevolucao, evento: LivroDevolvido) -> None:
        # A devolução já foi gravada: a falha de um observador não pode desfazê-la.
        try:
            observador.atualizar(evento)
        except Exception:
            logger.exception("falha em observador de devolucao")
