class BibliotecaError(Exception):
    """Erro base de todas as regras de negócio da biblioteca."""


class LivroNaoEncontradoError(BibliotecaError):
    """O livro informado não existe."""


class MembroNaoEncontradoError(BibliotecaError):
    """O membro informado não existe."""


class LivroIndisponivelError(BibliotecaError):
    """O livro já está emprestado."""


class EmprestimoNaoEncontradoError(BibliotecaError):
    """O empréstimo informado não existe."""


class EmprestimoJaDevolvidoError(BibliotecaError):
    """O empréstimo já foi devolvido antes."""


class LivroDisponivelError(BibliotecaError):
    """O livro está disponível: não há motivo para reservar."""
