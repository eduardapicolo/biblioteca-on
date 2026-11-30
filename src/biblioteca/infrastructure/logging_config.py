import json
import logging
import sys
from datetime import UTC, datetime

# Atributos que todo LogRecord já tem; o que sobrar veio de `extra=`.
_ATRIBUTOS_PADRAO = frozenset(
    logging.LogRecord("", 0, "", 0, "", (), None).__dict__
) | {"message", "asctime"}


class FormatadorJson(logging.Formatter):
    """Escreve cada log como uma linha JSON, com os campos extras no mesmo nível."""

    def format(self, record: logging.LogRecord) -> str:
        registro: dict[str, object] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "nivel": record.levelname,
            "logger": record.name,
            "mensagem": record.getMessage(),
        }
        for chave, valor in record.__dict__.items():
            if chave not in _ATRIBUTOS_PADRAO:
                registro[chave] = valor
        if record.exc_info:
            registro["excecao"] = self.formatException(record.exc_info)
        return json.dumps(registro, ensure_ascii=False, default=str)


def configurar_logs(nivel: str = "INFO") -> None:
    """Envia todos os logs da aplicação para a saída padrão, em JSON."""
    manipulador = logging.StreamHandler(sys.stdout)
    manipulador.setFormatter(FormatadorJson())
    raiz = logging.getLogger()
    raiz.handlers.clear()
    raiz.addHandler(manipulador)
    raiz.setLevel(nivel)
