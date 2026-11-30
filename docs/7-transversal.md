# 7. Padrão transversal: observabilidade

Padrão escolhido: **observabilidade** (livro, seção 18.5), com logs estruturados, métricas e
health check.

## Por que este sistema precisa dele



O aviso de reserva roda como efeito colateral da devolução e, pela forma como o Observer foi
implementado (ver [docs/6-gof.md](6-gof.md)), uma falha nele é registrada e não interrompe a devolução. Sem
logs estruturados, uma notificação perdida passaria despercebida. O health check também permite
que o Docker (ADR-0004) e qualquer monitor saibam se o banco está acessível.

## Onde está no código

**Logs estruturados em JSON.** O formatador está em
[`infrastructure/logging_config.py`](https://github.com/eduardapicolo/biblioteca-on/blob/fd54bc456c1ca2a5c44ad7b6ab357b239e935df4/src/biblioteca/infrastructure/logging_config.py#L12-L27). Cada requisição vira uma linha com
método, caminho, status e duração:

```python
logger.info(
    "requisicao",
    extra={
        "metodo": request.method,
        "caminho": request.url.path,
        "status": resposta.status_code,
        "duracao_ms": duracao_ms,
    },
)
```

Código completo do middleware em [`api/observabilidade.py`](https://github.com/eduardapicolo/biblioteca-on/blob/fd54bc456c1ca2a5c44ad7b6ab357b239e935df4/src/biblioteca/api/observabilidade.py#L38-L52).

**Health check.** `GET /health` executa `SELECT 1` no banco e responde 200 ou 503 em
[`api/observabilidade.py`](https://github.com/eduardapicolo/biblioteca-on/blob/fd54bc456c1ca2a5c44ad7b6ab357b239e935df4/src/biblioteca/api/observabilidade.py#L55-L64).

**Métricas.** `GET /metrics` devolve o total de requisições, a contagem por status HTTP e a
duração média, calculados pela classe `Metricas` no mesmo arquivo.

## Exemplo de saída

```json
{"timestamp": "2026-11-29T14:03:11+00:00", "nivel": "INFO", "logger": "biblioteca.http", "mensagem": "requisicao", "metodo": "POST", "caminho": "/emprestimos", "status": 201, "duracao_ms": 4.2}
```

## Limitações assumidas

As métricas ficam em memória e zeram ao reiniciar. Não há exportação para uma ferramenta como
Prometheus: para este escopo, o endpoint `/metrics` em JSON basta. Os testes que cobrem este padrão
estão em [`tests/test_observabilidade.py`](https://github.com/eduardapicolo/biblioteca-on/blob/fd54bc456c1ca2a5c44ad7b6ab357b239e935df4/tests/test_observabilidade.py#L1-L46).

Implementado em PR #18.
