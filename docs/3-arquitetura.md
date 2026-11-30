# 3. Arquitetura

## 3.1 Plano macro: monolito modular em camadas

O BibliotecaOn é um **monolito modular em camadas**, implantado como um único processo
([ADR-0001](../adrs/0001-monolito-modular-em-camadas.md)). A justificativa segue as seções
"Quando adotar", "Quando evitar" e "Custo real" dos capítulos 5 (Monolito em camadas) e 6
(Monolito modular) do livro da disciplina (ABREU, 2026). Em resumo, com as nossas palavras: o
livro trata o monolito modular como a escolha padrão para um sistema novo, mantido por uma
equipe, em que as transações cruzam vários assuntos; ele só perde quando várias equipes
precisam implantar em ritmos diferentes ou quando partes do sistema têm carga muito diferente.

- **Quando adotar:** uma equipe só, um domínio pequeno e ainda em descoberta, e transações que
  cruzam assuntos (a devolução mexe em empréstimo, multa e reserva de uma vez). O livro lembra
  que mover um módulo custa uma refatoração, enquanto mover um serviço custa migração de dados
  e contrato de rede. É exatamente o nosso caso.
- **Quando evitar:** quando várias equipes precisam liberar versões em ritmos diferentes, ou
  quando uma parte precisa escalar sozinha, porque o monolito escala inteiro ou não escala.
  Não é o nosso caso.
- **Custo real:** é o menor custo de operação entre os estilos do livro (um artefato, um
  processo, um banco). O custo que fica é de governança: todo o sistema sobe e cai junto, e a
  fronteira entre camadas só existe enquanto alguém a verifica. No nosso projeto essa
  verificação é feita pela regra de dependência das portas e pela revisão obrigatória de PR,
  sem uma função de aptidão automática, risco que o livro aponta e que aceitamos. Esse
  trade-off aparece em [docs/2-qualidade.md](2-qualidade.md).

> ABREU, Douglas Henrique Siqueira. *Estilos Arquiteturais de Software: guia de consulta*.
> 2026. Cap. 5, Monolito em camadas, seções 5.5 a 5.7; cap. 6, Monolito modular, seções 6.5
> a 6.7.

**Estilos considerados e descartados**

1. **Microsserviços:** a devolução de um livro mexe em empréstimo, multa e reserva na mesma
   operação. Separar em serviços traria consistência distribuída e chamadas de rede para um
   sistema de uma instância.
2. **Orientada a eventos com broker:** o único fluxo assíncrono (aviso de reserva) cabe em um
   Observer em memória. Um broker seria uma peça a mais para operar sem necessidade.

## 3.2 Plano interno: hexagonal simplificada

Decisão no [ADR-0003](../adrs/0003-arquitetura-hexagonal-simplificada.md). Cada pasta do código
corresponde a uma parte:

| Parte da arquitetura | Pasta do código |
|---|---|
| Domínio (entidades, erros, eventos, Strategy de multa) | `src/biblioteca/domain/` |
| Casos de uso e portas | `src/biblioteca/application/` |



| Adaptadores (SQLite, memória, notificadores, logs) | `src/biblioteca/infrastructure/` |
| Entrada HTTP e composição | `src/biblioteca/api/` |

```mermaid
flowchart LR
    api["api/<br/>rotas, erros, container"] --> application["application/<br/>serviços e portas"]
    application --> domain["domain/<br/>entidades e regras"]
    infrastructure["infrastructure/<br/>SQLite, notificadores, logs"] -. "implementa as portas" .-> application
    infrastructure --> domain
    api -. "monta as implementações" .-> infrastructure
```

## 3.3 Diagramas C4

Os rótulos dos conectores indicam o tipo: chamada, evento, fila, arquivo ou fluxo.

**Nível 1: contexto**

```mermaid
flowchart LR
    bibliotecario["Bibliotecário<br/>(pessoa)"]
    sistema["BibliotecaOn<br/>(sistema)"]
    leitor["Leitor<br/>(recebe aviso de reserva)"]
    bibliotecario -- "chamada HTTP" --> sistema
    sistema -- "fluxo: mensagem de aviso (simulada em log)" --> leitor
```

**Nível 2: contêineres**

```mermaid
flowchart LR
    bibliotecario["Bibliotecário"]
    subgraph docker["Contêiner Docker (ADR-0004)"]
        api["API FastAPI<br/>(Python 3.12)"]
    end
    banco[("SQLite<br/>arquivo biblioteca.db")]
    saida["Saída padrão<br/>(logs JSON)"]
    bibliotecario -- "chamada HTTP/JSON" --> api
    api -- "arquivo: leitura e escrita SQL" --> banco
    api -- "fluxo: logs estruturados" --> saida
```

**Nível 3: componentes da API**

```mermaid
flowchart TB
    subgraph api["api/"]
        rotas["rotas.py"]
        observabilidade["observabilidade.py"]
        container["container.py"]
    end
    subgraph application["application/"]
        emprestimo["EmprestimoService"]
        devolucao["DevolucaoService"]
        reserva["ReservaService"]
        cadastro["CadastroService"]
        multa["CalculadoraDeMulta"]
        eventos["PublicadorDeEventosSimples"]
        notificador["NotificadorDeReserva"]
        ports["ports.py (portas)"]
    end
    subgraph domain["domain/"]
        politica["multa.py (Strategy)"]
    end
    subgraph infrastructure["infrastructure/"]
        sqlite["sqlite.py"]
        notificadores["notificadores.py"]
    end
    rotas -- "chamada" --> emprestimo
    rotas -- "chamada" --> devolucao
    rotas -- "chamada" --> reserva
    rotas -- "chamada" --> cadastro
    devolucao -- "chamada" --> multa
    multa -- "chamada" --> politica
    devolucao -- "evento: LivroDevolvido" --> eventos
    eventos -- "evento: LivroDevolvido" --> notificador
    notificador -- "chamada" --> notificadores
    emprestimo -- "chamada" --> ports
    sqlite -. "implementa" .-> ports
    container -- "chamada: monta as dependências" --> sqlite
    observabilidade -- "chamada: SELECT 1" --> sqlite
```

## 3.4 Diagrama de sequência: devolução de um livro


Fluxo central do sistema. Código em
[`application/devolucao_service.py`](https://github.com/eduardapicolo/biblioteca-on/blob/6c0f226f5ece00a9d9fe3c3e6226c8787570ce64/src/biblioteca/application/devolucao_service.py#L10-L31).

```mermaid
sequenceDiagram
    actor B as Bibliotecário
    participant R as rotas (API)
    participant D as DevolucaoService
    participant M as CalculadoraDeMulta
    participant P as PoliticaMultaPorPerfil
    participant E as EmprestimosSqlite
    participant S as PublicadorDeEventosSimples
    participant O as NotificadorDeReserva
    participant N as Notificador
    B->>R: POST /emprestimos/:id/devolucao
    R->>D: devolver(id, hoje)
    D->>E: obter(id)
    E-->>D: Emprestimo
    D->>M: calcular(emprestimo, hoje)
    M->>P: calcular(perfil, dias_atraso)
    P-->>M: multa
    M-->>D: multa
    D->>E: salvar(emprestimo devolvido)
    D->>S: publicar(LivroDevolvido)
    S->>O: atualizar(evento)
    O->>N: notificar(destinatario, mensagem)
    R-->>B: 200 com o empréstimo
```
