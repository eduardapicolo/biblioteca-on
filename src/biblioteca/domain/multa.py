from decimal import Decimal

from biblioteca.domain.models import PerfilMembro


class PoliticaMultaPorPerfil:
    """Calcula a multa de acordo com o perfil do membro."""

    def calcular(self, perfil: PerfilMembro, dias_atraso: int) -> Decimal:
        if perfil == PerfilMembro.ALUNO:
            return Decimal("0.50") * dias_atraso
        if perfil == PerfilMembro.PROFESSOR:
            return Decimal("0.25") * max(dias_atraso - 3, 0)
        return Decimal("2.00") * dias_atraso
