# 2. Atributos de qualidade

Os três atributos mais importantes para o BibliotecaOn, seguindo a ISO/IEC 25010:2023
(livro, capítulo 2, seção 2.3).

## 2.1 Manutenibilidade (modificabilidade)

**Por que ele e não outro.** As regras de negócio da biblioteca mudam com frequência: valor da
multa, tolerância por perfil, canal de aviso. O custo de mudar essas regras é o que mais pesa na
vida do sistema.

**Decisões que o atendem.** Strategy na multa
([ADR-0005](../adrs/0005-strategy-para-politica-de-multa.md)), portas e adaptadores
([ADR-0003](../adrs/0003-arquitetura-hexagonal-simplificada.md)) e Factory Method nos
notificadores.

**Medida observável.** Adicionar um perfil novo de multa exige 1 classe nova e 1 linha no dicionário
de estratégias, e nenhum arquivo da pasta `application/` é alterado. O teste
[`test_novo_perfil_nao_exige_alterar_a_politica`](https://github.com/eduardapicolo/biblioteca-on/blob/fd54bc456c1ca2a5c44ad7b6ab357b239e935df4/tests/test_multa.py#L42-L45) demonstra isso.

## 2.2 Confiabilidade

**Por que ele e não outro.** Um erro de empréstimo (o mesmo livro com duas pessoas) quebra a
confiança no sistema. Também não pode acontecer de um aviso falho desfazer uma devolução.

**Decisões que o atendem.** SQLite com índice único parcial que impede dois empréstimos ativos
do mesmo livro ([ADR-0006](../adrs/0006-sqlite-substitui-memoria.md)) e Observer que isola
falhas de notificação (ver [docs/6-gof.md](6-gof.md)).

**Medida observável.** O teste
[`test_banco_impede_dois_emprestimos_ativos_do_mesmo_livro`](https://github.com/eduardapicolo/biblioteca-on/blob/fd54bc456c1ca2a5c44ad7b6ab357b239e935df4/tests/test_sqlite.py#L64-L69) passa, e o teste
[`test_falha_de_um_observador_nao_impede_os_demais`](https://github.com/eduardapicolo/biblioteca-on/blob/fd54bc456c1ca2a5c44ad7b6ab357b239e935df4/tests/test_observer_reserva.py#L60-L67) também.

## 2.3 Eficiência de desempenho

**Por que ele e não outro.** Quem empresta ou devolve um livro no balcão não espera mais que


um instante. Escalabilidade não é prioridade: a biblioteca é uma instância única.

**Decisões que o atendem.** Monolito sem chamadas de rede entre módulos
([ADR-0001](../adrs/0001-monolito-modular-em-camadas.md)) e banco local em arquivo, no mesmo
processo ([ADR-0006](../adrs/0006-sqlite-substitui-memoria.md)).

**Medida observável.** Meta: duração média por requisição abaixo de 100 ms. Medimos em
`/metrics` (`duracao_media_ms`) após cerca de 20 requisições locais e obtivemos 14.82 ms.

## 2.4 Trade-off assumido

Para ganhar manutenibilidade, pioramos de propósito a simplicidade do código. Uma conta que
caberia em três linhas virou 4 classes (Strategy), e criar um notificador passou por duas
hierarquias paralelas (Factory Method). Quem lê o código precisa conhecer os padrões para
seguir o fluxo.

Também assumimos um limite de escala: o SQLite com um processo único simplifica a implantação
(ADR-0004), mas impede rodar várias instâncias escrevendo no mesmo banco.
