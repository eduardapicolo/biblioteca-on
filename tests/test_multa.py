from decimal import Decimal

import pytest

from biblioteca.domain.models import PerfilMembro
from biblioteca.domain.multa import (
    EstrategiaDeMulta,
    MultaAluno,
    MultaProfessor,
    MultaVisitante,
    PoliticaMultaPorPerfil,
)


@pytest.mark.parametrize(
    ("perfil", "dias_atraso", "esperado"),
    [
        (PerfilMembro.ALUNO, 4, Decimal("2.00")),
        (PerfilMembro.ALUNO, 0, Decimal("0")),
        (PerfilMembro.PROFESSOR, 3, Decimal("0")),
        (PerfilMembro.PROFESSOR, 7, Decimal("1.00")),
        (PerfilMembro.VISITANTE, 2, Decimal("4.00")),
    ],
)
def test_multa_por_perfil(perfil, dias_atraso, esperado):
    assert PoliticaMultaPorPerfil().calcular(perfil, dias_atraso) == esperado


@pytest.mark.parametrize(
    "estrategia", [MultaAluno(), MultaProfessor(), MultaVisitante()]
)
def test_estrategias_sao_substituiveis(estrategia):
    assert estrategia.calcular(0) == Decimal("0")
    assert estrategia.calcular(10) >= Decimal("0")


class MultaIsenta(EstrategiaDeMulta):
    def calcular(self, dias_atraso: int) -> Decimal:
        return Decimal("0")


def test_novo_perfil_nao_exige_alterar_a_politica():
    politica = PoliticaMultaPorPerfil({PerfilMembro.ALUNO: MultaIsenta()})

    assert politica.calcular(PerfilMembro.ALUNO, 30) == Decimal("0")
