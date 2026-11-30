# 4. SOLID

## S: responsabilidade única

Cada caso de uso é uma classe com um único motivo para mudar: `EmprestimoService` só empresta,
`DevolucaoService` só devolve, `CalculadoraDeMulta` só descobre o perfil e delega o valor,
`CadastroService` só cadastra. Em
[`application/devolucao_service.py`](https://github.com/eduardapicolo/biblioteca-on/blob/6c0f226f5ece00a9d9fe3c3e6226c8787570ce64/src/biblioteca/application/devolucao_service.py#L23-L31):

```python
def devolver(self, emprestimo_id: int, hoje: date) -> Emprestimo:
    emprestimo = self._emprestimos.obter(emprestimo_id)
    ...
    multa = self._multas.calcular(emprestimo, hoje)
    emprestimo.registrar_devolucao(hoje, multa)
```

**Efeito:** uma mudança na regra de multa não toca o serviço de empréstimo, e uma mudança no prazo
não toca a devolução. Evitamos um serviço único com todas as regras da biblioteca.

## O: aberto para extensão, fechado para modificação

A multa começou como `if/elif` por perfil (PR #2) e foi refatorada para Strategy (PR #4).

**Antes:**

```python
if perfil == PerfilMembro.ALUNO:
    return Decimal("0.50") * dias_atraso
if perfil == PerfilMembro.PROFESSOR:
    return Decimal("0.25") * max(dias_atraso - 3, 0)
return Decimal("2.00") * dias_atraso
```

**Depois** ([`domain/multa.py`](https://github.com/eduardapicolo/biblioteca-on/blob/6c0f226f5ece00a9d9fe3c3e6226c8787570ce64/src/biblioteca/domain/multa.py#L37-L50)):

```python
class PoliticaMultaPorPerfil:
    def calcular(self, perfil: PerfilMembro, dias_atraso: int) -> Decimal:
        return self._estrategias[perfil].calcular(dias_atraso)
```

**Efeito:** um perfil novo é uma classe nova, sem editar a política. O teste
[`test_novo_perfil_nao_exige_alterar_a_politica`](https://github.com/eduardapicolo/biblioteca-on/blob/6c0f226f5ece00a9d9fe3c3e6226c8787570ce64/tests/test_multa.py#L42-L45) mostra isso.

## L: substituição de Liskov

Qualquer `EstrategiaDeMulta` pode ser usada no lugar de outra sem quebrar quem a chama, e o
mesmo vale para os `Notificador`. O teste parametrizado
[`test_estrategias_sao_substituiveis`](https://github.com/eduardapicolo/biblioteca-on/blob/6c0f226f5ece00a9d9fe3c3e6226c8787570ce64/tests/test_multa.py#L29-L34) aplica o mesmo contrato (sem atraso,
multa zero; nunca negativa) a todas as subclasses:

```python
@pytest.mark.parametrize(
    "estrategia", [MultaAluno(), MultaProfessor(), MultaVisitante()]
)
def test_estrategias_sao_substituiveis(estrategia):
    assert estrategia.calcular(0) == Decimal("0")
    assert estrategia.calcular(10) >= Decimal("0")
```

**Efeito:** evita uma subclasse que mude o comportamento esperado (por exemplo, devolvendo
valor negativo) e que obrigaria o chamador a checar o tipo.

## I: segregação de interfaces

As portas em [`application/ports.py`](https://github.com/eduardapicolo/biblioteca-on/blob/6c0f226f5ece00a9d9fe3c3e6226c8787570ce64/src/biblioteca/application/ports.py#L54-L59) são pequenas e separadas por assunto:

```python
class PoliticaMulta(Protocol):
    def calcular(self, perfil: PerfilMembro, dias_atraso: int) -> Decimal: ...


class PublicadorDeEventos(Protocol):
    def publicar(self, evento: LivroDevolvido) -> None: ...
```

**Efeito:** cada serviço depende só do que usa. Nos testes, `LivrosFake` implementa apenas
`obter`, em vez de um "repositório geral" com dezenas de métodos.

## D: inversão de dependência

Os serviços recebem portas no construtor e nunca importam SQLite, notificadores ou FastAPI.
Quem escolhe as implementações é a raiz de composição, em
[`api/container.py`](https://github.com/eduardapicolo/biblioteca-on/blob/6c0f226f5ece00a9d9fe3c3e6226c8787570ce64/src/biblioteca/api/container.py#L46-L52):

```python
return Container(
    cadastro=CadastroService(livros, membros),
    emprestimos=EmprestimoService(livros, membros, emprestimos),
    devolucoes=DevolucaoService(emprestimos, multas, publicador),
    reservas=ReservaService(livros, membros, emprestimos, reservas),
    banco=banco,
)
```

**Efeito:** trocamos os repositórios em memória por SQLite (ADR-0002 para ADR-0006) sem alterar
nenhum serviço, e os testes usam fakes em vez de banco.
