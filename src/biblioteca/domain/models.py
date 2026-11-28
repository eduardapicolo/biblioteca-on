from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum

from biblioteca.domain.errors import EmprestimoJaDevolvidoError


class PerfilMembro(Enum):
    ALUNO = "aluno"
    PROFESSOR = "professor"
    VISITANTE = "visitante"


@dataclass(frozen=True)
class Livro:
    id: int
    titulo: str
    autor: str


@dataclass(frozen=True)
class Membro:
    id: int
    nome: str
    perfil: PerfilMembro


@dataclass(frozen=True)
class Reserva:
    id: int
    livro_id: int
    membro_id: int


@dataclass
class Emprestimo:
    id: int
    livro_id: int
    membro_id: int
    data_emprestimo: date
    data_prevista: date
    data_devolucao: date | None = None
    multa: Decimal = Decimal("0")

    @property
    def esta_ativo(self) -> bool:
        return self.data_devolucao is None

    def dias_de_atraso(self, data_referencia: date) -> int:
        return max((data_referencia - self.data_prevista).days, 0)

    def registrar_devolucao(self, data: date, multa: Decimal) -> None:
        if not self.esta_ativo:
            raise EmprestimoJaDevolvidoError(self.id)
        self.data_devolucao = data
        self.multa = multa
