# ADR-0005: Strategy para a política de multa

- **Status:** Aceito
- **Implementado em:** PR #4 (refactor/strategy-multa)

## Contexto

A multa por atraso depende do perfil do membro: aluno paga R$ 0,50 por dia, professor tem
3 dias de tolerância e paga R$ 0,25 por dia depois disso, visitante paga R$ 2,00 por dia.
A primeira versão (PR #2) resolvia isso com um `if/elif` dentro de `PoliticaMultaPorPerfil`.
Cada novo perfil ou regra obrigava a editar essa mesma função, que mistura todas as regras.

## Decisão

Aplicar o padrão Strategy: uma classe abstrata `EstrategiaDeMulta` e uma subclasse por perfil
(`MultaAluno`, `MultaProfessor`, `MultaVisitante`). `PoliticaMultaPorPerfil` vira o contexto:
só escolhe a estratégia pelo perfil e delega o cálculo.

## Alternativas consideradas

- **if/elif por perfil (versão inicial):** descartada porque cada regra nova altera código
  que já funciona e a função cresce sem limite (code smell Switch Statements).
- **Tabela de valores por perfil (dicionário de percentuais):** descartada porque a regra do
  professor tem tolerância de dias, que não cabe em um simples valor por dia.
- **Regra de multa dentro da entidade `Emprestimo`:** descartada porque a entidade passaria a
  conhecer perfis de membro, misturando duas responsabilidades.

## Consequências

Positivas:

- Novo perfil ou regra é uma classe nova, sem editar as existentes (aberto/fechado).
- Cada regra é testada isoladamente.
- A estratégia pode ser trocada na hora de montar o sistema, sem mexer nos serviços.

Negativas:

- Mais classes e mais um nível de indireção para uma conta que cabia em três linhas.
- Quem lê o código precisa conhecer o padrão para seguir o fluxo.
