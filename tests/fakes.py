from decimal import Decimal

from biblioteca.application.notificacao import CriadorDeNotificador, Notificador
from biblioteca.domain.events import LivroDevolvido
from biblioteca.domain.models import Emprestimo, Livro, Membro, PerfilMembro, Reserva


class LivrosFake:
    def __init__(self, livros: list[Livro]) -> None:
        self._por_id = {livro.id: livro for livro in livros}

    def obter(self, livro_id: int) -> Livro | None:
        return self._por_id.get(livro_id)


class MembrosFake:
    def __init__(self, membros: list[Membro]) -> None:
        self._por_id = {membro.id: membro for membro in membros}

    def obter(self, membro_id: int) -> Membro | None:
        return self._por_id.get(membro_id)


class EmprestimosFake:
    def __init__(self) -> None:
        self._itens: dict[int, Emprestimo] = {}

    def proximo_id(self) -> int:
        return len(self._itens) + 1

    def obter(self, emprestimo_id: int) -> Emprestimo | None:
        return self._itens.get(emprestimo_id)

    def ativo_do_livro(self, livro_id: int) -> Emprestimo | None:
        return next(
            (
                item
                for item in self._itens.values()
                if item.livro_id == livro_id and item.esta_ativo
            ),
            None,
        )

    def salvar(self, emprestimo: Emprestimo) -> None:
        self._itens[emprestimo.id] = emprestimo


class ReservasFake:
    def __init__(self) -> None:
        self._itens: list[Reserva] = []

    def proximo_id(self) -> int:
        return len(self._itens) + 1

    def salvar(self, reserva: Reserva) -> None:
        self._itens.append(reserva)

    def primeira_da_fila(self, livro_id: int) -> Reserva | None:
        return next((r for r in self._itens if r.livro_id == livro_id), None)

    def remover(self, reserva_id: int) -> None:
        self._itens = [r for r in self._itens if r.id != reserva_id]


class PoliticaFake:
    """Multa fixa de R$ 1,00 por dia de atraso, para qualquer perfil."""

    def calcular(self, perfil: PerfilMembro, dias_atraso: int) -> Decimal:
        return Decimal("1.00") * dias_atraso


class PublicadorFake:
    def __init__(self) -> None:
        self.eventos: list[LivroDevolvido] = []

    def publicar(self, evento: LivroDevolvido) -> None:
        self.eventos.append(evento)


class NotificadorEspiao(Notificador):
    def __init__(self) -> None:
        self.enviadas: list[tuple[str, str]] = []

    def enviar(self, destinatario: str, mensagem: str) -> None:
        self.enviadas.append((destinatario, mensagem))


class CriadorEspiao(CriadorDeNotificador):
    def __init__(self) -> None:
        self.espiao = NotificadorEspiao()

    def criar_notificador(self) -> Notificador:
        return self.espiao
