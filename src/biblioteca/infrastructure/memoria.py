from biblioteca.domain.models import Emprestimo, Livro, Membro, Reserva


class _GeradorDeIds:
    """Compartilha a numeração sequencial entre os repositórios em memória."""

    def __init__(self) -> None:
        self._ultimo_id = 0

    def proximo_id(self) -> int:
        self._ultimo_id += 1
        return self._ultimo_id


class LivrosEmMemoria(_GeradorDeIds):
    def __init__(self) -> None:
        super().__init__()
        self._itens: dict[int, Livro] = {}

    def obter(self, livro_id: int) -> Livro | None:
        return self._itens.get(livro_id)

    def listar(self) -> list[Livro]:
        return list(self._itens.values())

    def salvar(self, livro: Livro) -> None:
        self._itens[livro.id] = livro


class MembrosEmMemoria(_GeradorDeIds):
    def __init__(self) -> None:
        super().__init__()
        self._itens: dict[int, Membro] = {}

    def obter(self, membro_id: int) -> Membro | None:
        return self._itens.get(membro_id)

    def listar(self) -> list[Membro]:
        return list(self._itens.values())

    def salvar(self, membro: Membro) -> None:
        self._itens[membro.id] = membro


class EmprestimosEmMemoria(_GeradorDeIds):
    def __init__(self) -> None:
        super().__init__()
        self._itens: dict[int, Emprestimo] = {}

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


class ReservasEmMemoria(_GeradorDeIds):
    def __init__(self) -> None:
        super().__init__()
        self._fila: list[Reserva] = []

    def salvar(self, reserva: Reserva) -> None:
        self._fila.append(reserva)

    def primeira_da_fila(self, livro_id: int) -> Reserva | None:
        return next((r for r in self._fila if r.livro_id == livro_id), None)

    def remover(self, reserva_id: int) -> None:
        self._fila = [r for r in self._fila if r.id != reserva_id]
