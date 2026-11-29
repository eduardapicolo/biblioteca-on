from datetime import date, timedelta

from biblioteca.application.ports import (
    EmprestimoRepository,
    LivroRepository,
    MembroRepository,
)
from biblioteca.domain.errors import (
    LivroIndisponivelError,
    LivroNaoEncontradoError,
    MembroNaoEncontradoError,
)
from biblioteca.domain.models import Emprestimo

PRAZO_EMPRESTIMO_DIAS = 14


class EmprestimoService:
    """Caso de uso: emprestar um livro a um membro."""

    def __init__(
        self,
        livros: LivroRepository,
        membros: MembroRepository,
        emprestimos: EmprestimoRepository,
    ) -> None:
        self._livros = livros
        self._membros = membros
        self._emprestimos = emprestimos

    def emprestar(self, livro_id: int, membro_id: int, hoje: date) -> Emprestimo:
        self._exigir_livro_existente(livro_id)
        self._exigir_membro_existente(membro_id)
        self._exigir_livro_livre(livro_id)
        emprestimo = Emprestimo(
            id=self._emprestimos.proximo_id(),
            livro_id=livro_id,
            membro_id=membro_id,
            data_emprestimo=hoje,
            data_prevista=hoje + timedelta(days=PRAZO_EMPRESTIMO_DIAS),
        )
        self._emprestimos.salvar(emprestimo)
        return emprestimo

    def _exigir_livro_existente(self, livro_id: int) -> None:
        if self._livros.obter(livro_id) is None:
            raise LivroNaoEncontradoError(livro_id)

    def _exigir_membro_existente(self, membro_id: int) -> None:
        if self._membros.obter(membro_id) is None:
            raise MembroNaoEncontradoError(membro_id)

    def _exigir_livro_livre(self, livro_id: int) -> None:
        if self._emprestimos.ativo_do_livro(livro_id) is not None:
            raise LivroIndisponivelError(livro_id)
