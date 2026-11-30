from biblioteca.application.ports import (
    EmprestimoRepository,
    LivroRepository,
    MembroRepository,
    ReservaRepository,
)
from biblioteca.domain.errors import (
    LivroDisponivelError,
    LivroNaoEncontradoError,
    MembroNaoEncontradoError,
)
from biblioteca.domain.models import Reserva


class ReservaService:
    """Caso de uso: entrar na fila de espera de um livro emprestado."""

    def __init__(
        self,
        livros: LivroRepository,
        membros: MembroRepository,
        emprestimos: EmprestimoRepository,
        reservas: ReservaRepository,
    ) -> None:
        self._livros = livros
        self._membros = membros
        self._emprestimos = emprestimos
        self._reservas = reservas

    def reservar(self, livro_id: int, membro_id: int) -> Reserva:
        if self._livros.obter(livro_id) is None:
            raise LivroNaoEncontradoError(livro_id)
        if self._membros.obter(membro_id) is None:
            raise MembroNaoEncontradoError(membro_id)
        if self._emprestimos.ativo_do_livro(livro_id) is None:
            raise LivroDisponivelError(livro_id)
        reserva = Reserva(
            id=self._reservas.proximo_id(), livro_id=livro_id, membro_id=membro_id
        )
        self._reservas.salvar(reserva)
        return reserva
