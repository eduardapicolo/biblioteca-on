# ADR-0004: Implantação em contêiner Docker

- **Status:** Aceito
- **Implementado em:** PR #15 (feat/docker)

## Contexto

O professor e os integrantes precisam rodar o sistema em máquinas diferentes, com versões de
Python possivelmente diferentes. O sistema é um único processo com um arquivo SQLite (ADR-0006).

## Decisão

Empacotar a API em uma imagem Docker baseada em `python:3.12-slim`, executada com
`docker compose`. O arquivo do banco fica em um volume (`/data`) para sobreviver à troca do
contêiner. Configuração por variáveis de ambiente (`BIBLIOTECA_DB`, `BIBLIOTECA_CANAL`).

## Alternativas consideradas

- **Rodar direto com `uvicorn` em ambiente virtual:** continua suportado e documentado no
  README, mas não foi a única opção porque depende da versão de Python de cada máquina.
- **Kubernetes:** descartada porque o sistema é uma única instância sem necessidade de
  orquestração, e o custo de operar um cluster não se justifica.
- **Serverless (função na nuvem):** descartada porque o SQLite em arquivo não combina com
  execução sem estado e porque exigiria conta e custo em provedor externo.

## Consequências

Positivas:

- Mesmo ambiente em qualquer máquina, com um único comando.
- A configuração fica fora do código.

Negativas:

- Exige Docker instalado para esse caminho.
- Uma única instância: não há alta disponibilidade nem escala horizontal.
