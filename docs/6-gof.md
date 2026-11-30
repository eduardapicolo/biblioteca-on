# 6. Padrões GoF

Três padrões do catálogo do Refactoring Guru, cada um nascido de um problema real do sistema.

## 6.1 Strategy (comportamental)

**Problema no projeto.** A multa de atraso muda conforme o perfil do membro (aluno, professor,
visitante). A versão inicial usava `if/elif` e crescia a cada regra nova (PR #2).

**Código.** Estratégias e contexto em
[`domain/multa.py`](https://github.com/eduardapicolo/biblioteca-on/blob/8b42226890aa0609be7e4fb0d03b8bc38bb7f870/src/biblioteca/domain/multa.py#L7-L11):

```python
class EstrategiaDeMulta(ABC):
    @abstractmethod
    def calcular(self, dias_atraso: int) -> Decimal: ...


class PoliticaMultaPorPerfil:
    def calcular(self, perfil: PerfilMembro, dias_atraso: int) -> Decimal:
        return self._estrategias[perfil].calcular(dias_atraso)
```

**Diagrama de classes.**

```mermaid
classDiagram


    class PoliticaMultaPorPerfil {
        +calcular(perfil, dias_atraso) Decimal
    }
    class EstrategiaDeMulta {
        <<abstract>>
        +calcular(dias_atraso) Decimal
    }
    class MultaAluno
    class MultaProfessor
    class MultaVisitante
    PoliticaMultaPorPerfil o-- EstrategiaDeMulta
    EstrategiaDeMulta <|-- MultaAluno
    EstrategiaDeMulta <|-- MultaProfessor
    EstrategiaDeMulta <|-- MultaVisitante
```

**Benefício.** Novo perfil é uma classe nova, sem editar as existentes. Cada regra tem teste próprio.

**Custo.** Mais classes e uma indireção para uma conta simples. Ver
[ADR-0005](../adrs/0005-strategy-para-politica-de-multa.md).

## 6.2 Factory Method (criacional)

**Problema no projeto.** O aviso de reserva pode sair por e-mail ou SMS, e o canal vem de
configuração (`BIBLIOTECA_CANAL`). Sem o padrão, o código que avisa o membro teria um `if` por
canal e conheceria cada tipo de notificador (PR #9).

**Código.** O criador abstrato fica em
[`application/notificacao.py`](https://github.com/eduardapicolo/biblioteca-on/blob/8b42226890aa0609be7e4fb0d03b8bc38bb7f870/src/biblioteca/application/notificacao.py#L11-L18) e os criadores concretos em
[`infrastructure/notificadores.py`](https://github.com/eduardapicolo/biblioteca-on/blob/8b42226890aa0609be7e4fb0d03b8bc38bb7f870/src/biblioteca/infrastructure/notificadores.py#L25-L27):

```python
class CriadorDeNotificador(ABC):
    @abstractmethod
    def criar_notificador(self) -> Notificador: ...

    def notificar(self, destinatario: str, mensagem: str) -> None:
        self.criar_notificador().enviar(destinatario, mensagem)


class CriadorEmail(CriadorDeNotificador):
    def criar_notificador(self) -> Notificador:
        return NotificadorEmail()
```

**Diagrama de classes.**

```mermaid
classDiagram
    class CriadorDeNotificador {
        <<abstract>>
        +criar_notificador() Notificador
        +notificar(destinatario, mensagem)
    }
    class Notificador {
        <<abstract>>
        +enviar(destinatario, mensagem)
    }
    class CriadorEmail
    class CriadorSms
    class NotificadorEmail
    class NotificadorSms
    CriadorDeNotificador <|-- CriadorEmail
    CriadorDeNotificador <|-- CriadorSms
    Notificador <|-- NotificadorEmail
    Notificador <|-- NotificadorSms
    CriadorEmail ..> NotificadorEmail : cria
    CriadorSms ..> NotificadorSms : cria
    NotificadorDeReserva --> CriadorDeNotificador
```

**Benefício.** `NotificadorDeReserva` depende só das abstrações. Um canal novo (por exemplo,
push) é um par de classes novo.

**Custo.** Duas hierarquias paralelas (criadores e notificadores) para escolher entre duas
classes. Hoje os canais apenas registram a mensagem em log, sem enviar de verdade.

## 6.3 Observer (comportamental)

**Problema no projeto.** Quando um livro é devolvido, o primeiro da fila de reserva precisa ser
avisado. Colocar isso dentro de `DevolucaoService` faria a devolução conhecer reservas e
notificações (PR #11).

**Código.** `DevolucaoService` só publica o evento `LivroDevolvido`. O sujeito e o observador


ficam em [`application/eventos.py`](https://github.com/eduardapicolo/biblioteca-on/blob/8b42226890aa0609be7e4fb0d03b8bc38bb7f870/src/biblioteca/application/eventos.py#L16-L35) e o observador concreto em
[`application/notificador_de_reserva.py`](https://github.com/eduardapicolo/biblioteca-on/blob/8b42226890aa0609be7e4fb0d03b8bc38bb7f870/src/biblioteca/application/notificador_de_reserva.py#L11-L32):

```python
def publicar(self, evento: LivroDevolvido) -> None:
    for observador in self._observadores:
        self._avisar(observador, evento)
```

**Diagrama de classes.**

```mermaid
classDiagram
    class PublicadorDeEventosSimples {
        +inscrever(observador)
        +publicar(evento)
    }
    class ObservadorDeDevolucao {
        <<abstract>>
        +atualizar(evento)
    }
    class NotificadorDeReserva {
        +atualizar(evento)
    }
    class DevolucaoService {
        +devolver(emprestimo_id, hoje)
    }
    PublicadorDeEventosSimples o-- ObservadorDeDevolucao
    ObservadorDeDevolucao <|-- NotificadorDeReserva
    DevolucaoService ..> PublicadorDeEventosSimples : publica LivroDevolvido
```

**Benefício.** A devolução não sabe quem reage a ela. Dá para inscrever outro observador (por
exemplo, estatísticas) sem tocar em `DevolucaoService`.

**Custo.** O fluxo fica mais difícil de seguir, porque o efeito (a notificação) está longe da
causa (a devolução). Uma falha em observador é registrada em log e não desfaz a devolução, então
um aviso pode se perder sem o usuário saber.
