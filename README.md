# BibliotecaOn

Sistema de empréstimo de livros com multa por perfil de leitor, fila de reserva e aviso ao
primeiro da fila quando o livro volta. Projeto final de Padrões e Arquitetura de Software
(PUC-Campinas, 2026-2).

## Integrantes

- Eduarda Picolo Barboza
- Caio Eduardo Monforte Medeiros
- João Pedro Barbosa da Silva
- Matheus Fernando de Camargo
- Gabriel Valdo Duarte
- Henrique Creolezi

## Como instalar e rodar

Requisitos: Python 3.12 ou superior.

```bash
git clone https://github.com/eduardapicolo/biblioteca-on.git
cd biblioteca-on
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn biblioteca.api.app:criar_app --factory --app-dir src
```

A API fica em http://localhost:8000 e a documentação interativa em http://localhost:8000/docs.
O banco é o arquivo `biblioteca.db`, criado na primeira execução.

### Com Docker

```bash
docker compose up --build
```

### Configuração (variáveis de ambiente)

| Variável | Padrão | Para que serve |
|---|---|---|
| `BIBLIOTECA_DB` | `biblioteca.db` | Caminho do arquivo SQLite |
| `BIBLIOTECA_CANAL` | `email` | Canal de aviso de reserva (`email` ou `sms`) |
| `BIBLIOTECA_LOG_NIVEL` | `INFO` | Nível dos logs JSON |

## Experimente (exemplo de uso)

```bash
curl -X POST localhost:8000/livros -H "Content-Type: application/json" \
  -d '{"titulo": "Clean Code", "autor": "Robert C. Martin"}'
curl -X POST localhost:8000/membros -H "Content-Type: application/json" \
  -d '{"nome": "Ana", "perfil": "aluno"}'
curl -X POST localhost:8000/emprestimos -H "Content-Type: application/json" \
  -d '{"livro_id": 1, "membro_id": 1}'
curl -X POST localhost:8000/emprestimos/1/devolucao
```

| Método e rota | O que faz |
|---|---|
| `GET /livros`, `POST /livros` | Lista e cadastra livros |
| `GET /membros`, `POST /membros` | Lista e cadastra membros (perfil: aluno, professor, visitante) |
| `POST /emprestimos` | Empresta um livro (prazo de 14 dias) |
| `POST /emprestimos/{id}/devolucao` | Devolve e calcula a multa |
| `POST /reservas` | Entra na fila de um livro emprestado |
| `GET /health`, `GET /metrics` | Saúde do sistema e métricas |

## Qualidade

```bash


ruff check .
ruff format --check .
pytest
```

O mesmo roda no GitHub Actions em todo PR (`.github/workflows/ci.yml`).

## Mapa da documentação

| Documento | Conteúdo |
|---|---|
| [docs/1-contexto.md](docs/1-contexto.md) | Problema e escopo |
| [docs/2-qualidade.md](docs/2-qualidade.md) | Atributos de qualidade e trade-off |
| [docs/3-arquitetura.md](docs/3-arquitetura.md) | Estilo, diagramas C4 e sequência |
| [docs/4-solid.md](docs/4-solid.md) | SOLID no código |
| [docs/5-clean-code.md](docs/5-clean-code.md) | Clean Code, linter e testes |
| [docs/6-gof.md](docs/6-gof.md) | Strategy, Factory Method e Observer |
| [docs/7-transversal.md](docs/7-transversal.md) | Observabilidade |
| [docs/8-conclusao.md](docs/8-conclusao.md) | Conclusão e referências |
| [adrs/](adrs/) | Seis decisões de arquitetura (ADR-0006 substitui o ADR-0002) |
| [diagrams/](diagrams/) | Fontes dos diagramas em Mermaid |

## Como trabalhamos

- `main` protegido: toda mudança entra por pull request com a aprovação de outra pessoa.
- Um branch por mudança (`feat/...`, `fix/...`, `docs/...`, `refactor/...`).
- Commits no padrão Conventional Commits.
- Estratégia de merge única: **squash**.
