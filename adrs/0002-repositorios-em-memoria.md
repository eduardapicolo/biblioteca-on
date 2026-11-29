# ADR-0002: Repositórios em memória para os dados

- **Status:** Substituído pelo [ADR-0006](0006-sqlite-substitui-memoria.md)
- **Implementado em:** [PR #5](https://github.com/eduardapicolo/biblioteca-on/pull/5) (feat/repositorios-em-memoria)

## Contexto

O sistema precisa guardar livros, membros, empréstimos e reservas. Nesta fase do projeto
estamos definindo as regras de negócio, os padrões e a API. Ainda não há exigência de
persistência entre execuções, e o prazo do trabalho é curto.

## Decisão

Guardar os dados em estruturas Python (dicionários e listas) dentro de repositórios que
implementam as portas definidas em `application/ports.py`. Os serviços não sabem onde os dados
ficam, então a decisão pode ser trocada depois sem mexer nas regras de negócio.

## Alternativas consideradas

- **Arquivos JSON:** descartada porque exige serializar datas e valores monetários na mão e
  criar controle de concorrência, sem ganho sobre um banco de verdade.
- **SQLite desde o início:** descartada por enquanto porque o esquema ainda estava mudando
  conforme as regras de reserva e multa eram definidas.
- **PostgreSQL:** descartada porque exige um servidor à parte, o que é excessivo para o
  tamanho e o prazo do trabalho.

## Consequências

Positivas:

- Implementação simples e testes rápidos, sem infraestrutura.
- Valida que as portas realmente isolam o domínio da persistência.

Negativas:

- Os dados somem ao reiniciar o sistema.
- Não serve para uso real nem para mais de um processo.
