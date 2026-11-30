# 5. Clean Code

## 5.1 Nomes claros

Serviços, métodos e erros dizem o que fazem, sem abreviações. Em
[`application/calculadora_multa.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/application/calculadora_multa.py#L16-L21):

```python
class CalculadoraDeMulta:
    def calcular(self, emprestimo: Emprestimo, data_devolucao: date) -> Decimal:

        membro = self._membros.obter(emprestimo.membro_id)
        ...
        dias_atraso = emprestimo.dias_de_atraso(data_devolucao)
        return self._politica.calcular(membro.perfil, dias_atraso)
```

## 5.2 Funções pequenas, com uma responsabilidade e poucos parâmetros

`EmprestimoService.emprestar` só orquestra, e cada verificação é uma função de uma linha útil em
[`application/emprestimo_service.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/application/emprestimo_service.py#L31-L55):

```python
def _exigir_livro_livre(self, livro_id: int) -> None:
    if self._emprestimos.ativo_do_livro(livro_id) is not None:
        raise LivroIndisponivelError(livro_id)
```

O linter limita a complexidade (`max-complexity = 8`) e os parâmetros (`max-args = 5`, ajustado
no PR #11 porque `ReservaService` recebe 4 dependências).

## 5.3 Ausência de duplicação relevante

Os quatro repositórios SQLite compartilham conexão, trava e geração de ids em um só lugar, a
classe `BancoSqlite`, em [`infrastructure/sqlite.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/infrastructure/sqlite.py#L40-L65). A lista de colunas do
empréstimo é uma constante (`_COLUNAS_EMPRESTIMO`) usada nas consultas, e os repositórios em
memória reaproveitam `_GeradorDeIds` em
[`infrastructure/memoria.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/infrastructure/memoria.py#L4-L12).

## 5.4 Baixo acoplamento e alta coesão

Os serviços dependem de portas pequenas (`application/ports.py`), não de classes concretas.
`DevolucaoService` não conhece reservas nem notificações: só publica um evento (ver
[docs/6-gof.md](6-gof.md)). Cada módulo tem um assunto: `domain/` (regras), `application/` (casos de
uso), `infrastructure/` (banco, logs, notificadores) e `api/` (HTTP).

## 5.5 Comentários só para explicar o porquê

O código evita comentários que repetem o que a linha faz. Os que existem explicam decisões, como
em `PublicadorDeEventosSimples._avisar`
([`application/eventos.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/application/eventos.py#L29-L35)):

```python
# A devolução já foi gravada: a falha de um observador não pode desfazê-la.
try:
    observador.atualizar(evento)
except Exception:
    logger.exception("falha em observador de devolucao")
```

## 5.6 Tratamento de erro explícito

As regras de negócio têm exceções próprias em [`domain/errors.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/domain/errors.py#L1-L26), todas
derivadas de `BibliotecaError`. A API as traduz em 404 ou 409 com uma mensagem clara em
[`api/erros.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/api/erros.py#L14-L28), em vez de devolver erro 500 genérico. Um canal de notificação
inválido falha na inicialização com `ValueError` e mensagem explícita
([`infrastructure/notificadores.py`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/src/biblioteca/infrastructure/notificadores.py#L41-L45)).

## 5.7 Linter, formatador e testes

**Ferramenta:** ruff, configurado em [`pyproject.toml`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/pyproject.toml#L1-L14) e executado no GitHub
Actions em todo PR ([`.github/workflows/ci.yml`](https://github.com/eduardapicolo/biblioteca-on/blob/f79eb015178b986ef3f5d988a28b731ec8abe530/.github/workflows/ci.yml#L1-L20)).

**Regras ligadas:** `E` e `F` (erros e pyflakes), `I` (ordem dos imports), `N` (nomes), `UP`
(sintaxe moderna), `B` (bugs comuns), `SIM` (simplificações), `C90` (complexidade) e `PL`
(pylint, que inclui limite de parâmetros).

**Comandos:**

```bash
ruff check .
ruff format --check .
pytest
```

**Estado da `main`:** os três comandos passam sem erro (ver o último workflow verde em
Actions: https://github.com/eduardapicolo/biblioteca-on/actions/runs/46467549415).

**Testes (pytest):** cobrem as regras de empréstimo e devolução, multa por perfil e as
estratégias, o Factory Method, o Observer e a fila de reservas, os repositórios em memória e
SQLite (incluindo o índice que impede dois empréstimos ativos), a API HTTP e a observabilidade.

## 5.8 Code smells removidos

A refatoração do PR #4 removeu o code smell **Switch Statements** (um `if/elif` por perfil


de membro) usando a técnica **Replace Conditional with Polymorphism**, que resultou no
Strategy descrito no [ADR-0005](../adrs/0005-strategy-para-politica-de-multa.md). Os testes não
mudaram entre o PR anterior e o PR da refatoração, o que mostra que o comportamento foi mantido.
