# 8. Conclusão

## O que funcionou

- Isolar o domínio atrás de portas permitiu trocar os repositórios em memória por SQLite sem
  alterar nenhum serviço (ADR-0002 substituído pelo ADR-0006).
- Os casos de teste de multa por perfil foram preservados durante a refatoração para Strategy.
  A refatoração acrescentou testes de substituição e extensão das estratégias.


- O índice único parcial no SQLite garantiu a regra "um empréstimo ativo por livro" no banco,
  não só no código.
- Os PRs pequenos com revisão cruzada deixaram o histórico fácil de auditar.

## O que não funcionou

- Os canais de notificação apenas registram log: não enviam e-mail ou SMS de verdade.
- Os ids são calculados como "maior id + 1", o que não é seguro com vários processos
  escrevendo ao mesmo tempo.
- As métricas ficam em memória e zeram a cada reinício.

## O que faríamos diferente

- Começar a documentação (ADRs e diagramas) junto com o código, em vez de concentrar no fim.
- Usar uma coluna autoincremento no banco para os ids.
- Adicionar autenticação e um canal real de notificação.
- Definir desde o início quem revisa o PR de quem, para não acumular revisões no último dia.

## Referências

- ABREU, Douglas Henrique Siqueira. *Estilos Arquiteturais de Software: guia de consulta*. 2026.
- REFACTORING.GURU. *Catálogo de padrões de projeto*. https://refactoring.guru/pt-br/design-patterns
- REFACTORING.GURU. *Catálogo de code smells e técnicas de refatoração*. https://refactoring.guru/pt-br/refactoring
- NYGARD, Michael. *Documenting Architecture Decisions*. 2011. https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
- BROWN, Simon. *The C4 model for visualising software architecture*. https://c4model.com
- GAMMA, Erich et al. *Design Patterns: Elements of Reusable Object-Oriented Software*. Addison-Wesley, 1994.
- MARTIN, Robert C. *Clean Code*. Prentice Hall, 2008.
- FastAPI, ruff e SQLite: documentação oficial dos projetos (https://fastapi.tiangolo.com, https://docs.astral.sh/ruff, https://www.sqlite.org/docs.html).
