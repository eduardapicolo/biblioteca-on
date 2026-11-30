from abc import ABC, abstractmethod


class Notificador(ABC):
    """Produto: sabe enviar uma mensagem por um canal."""

    @abstractmethod
    def enviar(self, destinatario: str, mensagem: str) -> None: ...


class CriadorDeNotificador(ABC):
    """Criador do Factory Method: as subclasses decidem qual Notificador criar."""

    @abstractmethod
    def criar_notificador(self) -> Notificador: ...

    def notificar(self, destinatario: str, mensagem: str) -> None:
        self.criar_notificador().enviar(destinatario, mensagem)
