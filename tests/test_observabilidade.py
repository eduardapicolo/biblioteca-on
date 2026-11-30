import json
import logging
import sqlite3

from biblioteca.infrastructure.logging_config import FormatadorJson


def test_health_informa_que_o_banco_esta_ok(cliente):
    resposta = cliente.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok", "banco": "ok"}


def test_health_retorna_503_quando_o_banco_falha(cliente, monkeypatch):
    def banco_fora_do_ar(*_args):
        raise sqlite3.OperationalError("banco fora do ar")

    banco = cliente.app.state.container.banco
    monkeypatch.setattr(banco, "consultar", banco_fora_do_ar)

    resposta = cliente.get("/health")

    assert resposta.status_code == 503
    assert resposta.json()["status"] == "indisponivel"


def test_metrics_conta_as_requisicoes(cliente):
    cliente.get("/livros")
    cliente.get("/livros")

    resumo = cliente.get("/metrics").json()

    assert resumo["total_requisicoes"] >= 2
    assert resumo["por_status"]["200"] >= 2


def test_formatador_json_inclui_campos_extras():
    registro = logging.LogRecord("t", logging.INFO, "arquivo.py", 1, "ola", (), None)
    registro.metodo = "GET"

    linha = json.loads(FormatadorJson().format(registro))

    assert linha["mensagem"] == "ola"
    assert linha["nivel"] == "INFO"
    assert linha["metodo"] == "GET"
