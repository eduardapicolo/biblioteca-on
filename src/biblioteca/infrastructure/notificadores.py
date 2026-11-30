import logging

from biblioteca.application.notificacao import CriadorDeNotificador, Notificador

logger = logging.getLogger("biblioteca.notificacao")


class NotificadorEmail(Notificador):
    def enviar(self, destinatario: str, mensagem: str) -> None:
        logger.info(
            "notificacao enviada",
            extra={"canal": "email", "destinatario": destinatario, "texto": mensagem},
        )


class NotificadorSms(Notificador):
    def enviar(self, destinatario: str, mensagem: str) -> None:

        logger.info(
            "notificacao enviada",
            extra={"canal": "sms", "destinatario": destinatario, "texto": mensagem},
        )


class CriadorEmail(CriadorDeNotificador):
    def criar_notificador(self) -> Notificador:
        return NotificadorEmail()


class CriadorSms(CriadorDeNotificador):
    def criar_notificador(self) -> Notificador:
        return NotificadorSms()


_CRIADORES: dict[str, type[CriadorDeNotificador]] = {
    "email": CriadorEmail,
    "sms": CriadorSms,
}


def criador_por_canal(canal: str) -> CriadorDeNotificador:
    try:
        return _CRIADORES[canal.lower()]()
    except KeyError:
        raise ValueError(f"Canal de notificação desconhecido: {canal}") from None
