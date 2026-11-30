import logging

import pytest

from biblioteca.infrastructure.notificadores import (
    CriadorEmail,
    CriadorSms,
    NotificadorEmail,
    NotificadorSms,
    criador_por_canal,
)


def test_cada_criador_produz_o_seu_notificador():
    assert isinstance(CriadorEmail().criar_notificador(), NotificadorEmail)
    assert isinstance(CriadorSms().criar_notificador(), NotificadorSms)


def test_criador_por_canal_escolhe_pelo_nome():
    assert isinstance(criador_por_canal("SMS"), CriadorSms)


def test_canal_desconhecido_gera_erro_claro():
    with pytest.raises(ValueError, match="desconhecido"):
        criador_por_canal("pombo-correio")


def test_notificar_registra_canal_e_destinatario(caplog):
    with caplog.at_level(logging.INFO, logger="biblioteca.notificacao"):
        CriadorEmail().notificar("Ana", "Seu livro chegou")

    registro = caplog.records[0]
    assert registro.canal == "email"
    assert registro.destinatario == "Ana"
