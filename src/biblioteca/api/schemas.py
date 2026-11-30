from pydantic import BaseModel, Field

from biblioteca.domain.models import PerfilMembro


class LivroEntrada(BaseModel):
    titulo: str = Field(min_length=1)
    autor: str = Field(min_length=1)


class MembroEntrada(BaseModel):
    nome: str = Field(min_length=1)
    perfil: PerfilMembro


class EmprestimoEntrada(BaseModel):
    livro_id: int
    membro_id: int


class ReservaEntrada(BaseModel):
    livro_id: int
    membro_id: int
