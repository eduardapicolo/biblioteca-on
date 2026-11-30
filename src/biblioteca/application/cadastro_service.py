from biblioteca.application.ports import LivroRepository, MembroRepository
from biblioteca.domain.models import Livro, Membro, PerfilMembro


class CadastroService:
    """Caso de uso: cadastrar e listar livros e membros."""

    def __init__(self, livros: LivroRepository, membros: MembroRepository) -> None:
        self._livros = livros
        self._membros = membros

    def cadastrar_livro(self, titulo: str, autor: str) -> Livro:
        livro = Livro(id=self._livros.proximo_id(), titulo=titulo, autor=autor)
        self._livros.salvar(livro)
        return livro

    def listar_livros(self) -> list[Livro]:
        return self._livros.listar()

    def cadastrar_membro(self, nome: str, perfil: PerfilMembro) -> Membro:
        membro = Membro(id=self._membros.proximo_id(), nome=nome, perfil=perfil)
        self._membros.salvar(membro)
        return membro

    def listar_membros(self) -> list[Membro]:
        return self._membros.listar()
