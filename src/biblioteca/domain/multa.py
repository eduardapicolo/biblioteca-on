from abc import ABC, abstractmethod
from decimal import Decimal

from biblioteca.domain.models import PerfilMembro


class EstrategiaDeMulta(ABC):
    """Regra de cálculo da multa para um perfil de membro."""

    @abstractmethod
    def calcular(self, dias_atraso: int) -> Decimal: ...


class MultaAluno(EstrategiaDeMulta):
    VALOR_POR_DIA = Decimal("0.50")

    def calcular(self, dias_atraso: int) -> Decimal:
        return self.VALOR_POR_DIA * dias_atraso


class MultaProfessor(EstrategiaDeMulta):
    VALOR_POR_DIA = Decimal("0.25")
    DIAS_DE_TOLERANCIA = 3

    def calcular(self, dias_atraso: int) -> Decimal:
        dias_cobrados = max(dias_atraso - self.DIAS_DE_TOLERANCIA, 0)
        return self.VALOR_POR_DIA * dias_cobrados


class MultaVisitante(EstrategiaDeMulta):
    VALOR_POR_DIA = Decimal("2.00")

    def calcular(self, dias_atraso: int) -> Decimal:
        return self.VALOR_POR_DIA * dias_atraso


class PoliticaMultaPorPerfil:
    """Contexto do Strategy: escolhe a estratégia pelo perfil do membro."""

    def __init__(
        self, estrategias: dict[PerfilMembro, EstrategiaDeMulta] | None = None
    ) -> None:
        self._estrategias = estrategias or {
            PerfilMembro.ALUNO: MultaAluno(),
            PerfilMembro.PROFESSOR: MultaProfessor(),
            PerfilMembro.VISITANTE: MultaVisitante(),
        }

    def calcular(self, perfil: PerfilMembro, dias_atraso: int) -> Decimal:
        return self._estrategias[perfil].calcular(dias_atraso)
