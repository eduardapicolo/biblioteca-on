# ADR-0003: Organização interna hexagonal simplificada (portas e adaptadores)

- **Status:** Aceito
- **Implementado em:** [PR #1](https://github.com/eduardapicolo/biblioteca-on/pull/1) (feat/dominio-e-portas)

## Contexto

As regras de negócio (prazo, multa, fila de reserva) precisam poder mudar e ser testadas sem
depender de banco de dados, HTTP ou envio de mensagens. Além disso, a persistência vai mudar
durante o trabalho (memória, depois SQLite).




## Decisão

Organizar o código em quatro pastas, com dependências apontando para dentro:

- `domain/`: entidades, erros, eventos e regras de multa. Não depende de nada do projeto.
- `application/`: casos de uso (serviços) e **portas** (`ports.py`, interfaces `Protocol`).
  Depende só do `domain`.
- `infrastructure/`: **adaptadores** que implementam as portas (SQLite, memória, notificadores,
  logs). Depende de `application` e `domain`.
- `api/`: entrada HTTP e a raiz de composição (`container.py`), único lugar que conhece as
  implementações concretas.

## Alternativas consideradas

- **MVC em camadas com o banco no centro:** descartada porque acopla as regras ao acesso a dados
  e dificulta testar sem banco.
- **Clean Architecture completa (casos de uso, presenters, gateways, DTOs):** descartada porque
  acrescenta muitas classes de tradução para um sistema deste tamanho. Ficamos com a versão
  simplificada, que mantém a ideia principal (inversão de dependência).

## Consequências

Positivas:

- Os serviços são testados com fakes simples, sem banco e sem servidor.
- A troca de memória por SQLite não alterou nenhum serviço.
- Cada pasta tem um motivo único para mudar.

Negativas:

- Mais arquivos e mais indireção do que um CRUD direto.
- A montagem (`container.py`) precisa ser atualizada a cada dependência nova.
