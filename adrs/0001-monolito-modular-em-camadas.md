# ADR-0001: Monolito modular em camadas como estrutura geral

- **Status:** Aceito
- **Implementado em:** [PR #1](https://github.com/eduardapicolo/biblioteca-on/pull/1) (feat/dominio-e-portas)

## Contexto

O BibliotecaOn atende uma biblioteca de porte pequeno: uma única instância, poucos usuários
simultâneos e um grupo de 6 pessoas com poucos dias para entregar. É preciso decidir se o
sistema nasce como um bloco só (monolito) ou como serviços distribuídos.

## Decisão

Um monolito modular em camadas, implantado como um único processo. Os módulos são separados por
responsabilidade (`domain`, `application`, `infrastructure`, `api`), com regras de dependência
claras (ADR-0003). A comunicação entre módulos é chamada de função em memória.

## Alternativas consideradas

- **Microsserviços (empréstimos, reservas, notificações):** descartada porque o domínio é
  pequeno e fortemente ligado (a devolução mexe em empréstimo, multa e reserva na mesma
  operação). Dividir criaria chamadas de rede, consistência entre serviços e operação de vários
  contêineres, custo desproporcional ao tamanho do sistema.
- **Arquitetura orientada a eventos com broker de mensagens:** descartada porque o único fluxo
  assíncrono (aviso de reserva) cabe em um Observer em memória. Um broker acrescentaria uma
  peça de infraestrutura para operar sem necessidade real.

## Consequências

Positivas:

- Simples de rodar, testar e depurar: um processo, um banco.
- Sem latência nem falhas de rede entre módulos.
- As fronteiras entre módulos permitem extrair um serviço no futuro, se for preciso.

Negativas:

- Todo o sistema escala e é implantado junto.
- Uma falha grave derruba tudo.
- Exige disciplina do grupo para manter as camadas separadas, pois nada impede tecnicamente
  um import indevido.
