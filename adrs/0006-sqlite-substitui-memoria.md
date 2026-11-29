# ADR-0006: SQLite para persistência dos dados

- **Status:** Aceito (substitui o [ADR-0002](0002-repositorios-em-memoria.md))
- **Implementado em:** [PR #6](https://github.com/eduardapicolo/biblioteca-on/pull/6) (feat/repositorios-sqlite)

## Contexto

Os repositórios em memória (ADR-0002) serviram para definir as regras e a API, mas perdem
os dados ao reiniciar. A API e o Docker (ADR-0004) precisam de persistência. Além disso, uma
regra crítica do sistema, "um livro não pode ter dois empréstimos ativos", fica mais segura
quando o próprio banco a garante.

## Decisão

Usar SQLite (biblioteca padrão `sqlite3`) como armazenamento. As portas de repositório não
mudaram, então os serviços continuam iguais. Uma classe `BancoSqlite` centraliza a conexão
e a trava, e um índice único parcial (`ux_emprestimo_ativo`) garante a regra do empréstimo ativo.

## Alternativas consideradas

- **Manter os repositórios em memória:** descartada porque não persiste e não garante a regra
  de empréstimo ativo quando há mais de uma requisição ao mesmo tempo.
- **PostgreSQL:** descartada porque exige um servidor à parte e configuração extra, sem
  necessidade para um sistema de uma única instância.
- **Arquivos JSON:** descartada porque não oferece transações nem restrições de integridade.

## Consequências

Positivas:

- Dados persistem entre execuções (um arquivo, fácil de levar em volume Docker).
- A integridade do empréstimo ativo é garantida pelo banco, não só pelo código.
- Não exige servidor nem dependência externa.

Negativas:


- Um único processo escreve no banco. Para escalar para várias instâncias, seria preciso
  trocar de banco.
- Os identificadores são calculados como "maior id + 1", o que não é seguro para vários
  processos escrevendo ao mesmo tempo.
- Os testes de SQLite são um pouco mais lentos que os de memória.
