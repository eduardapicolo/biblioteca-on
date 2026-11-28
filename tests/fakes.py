from decimal import Decimal

from biblioteca.domain.events import LivroDevolvido
from biblioteca.domain.models import Emprestimo, Livro, Membro, PerfilMembro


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


class PoliticaFake:
    """Multa fixa de R$ 1,00 por dia de atraso, para qualquer perfil."""

    def calcular(self, perfil: PerfilMembro, dias_atraso: int) -> Decimal:
        return Decimal("1.00") * dias_atraso


class PublicadorFake:
    def __init__(self) -> None:
        self.eventos: list[LivroDevolvido] = []

    def publicar(self, evento: LivroDevolvido) -> None:
        self.eventos.append(evento)
