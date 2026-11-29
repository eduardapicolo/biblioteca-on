from datetime import date
from decimal import Decimal

from biblioteca.application.ports import MembroRepository, PoliticaMulta
from biblioteca.domain.errors import MembroNaoEncontradoError
from biblioteca.domain.models import Emprestimo


class CalculadoraDeMulta:
    """Descobre o perfil do membro e delega o valor à política de multa."""

    def __init__(self, membros: MembroRepository, politica: PoliticaMulta) -> None:
        self._membros = membros
        self._politica = politica

    def calcular(self, emprestimo: Emprestimo, data_devolucao: date) -> Decimal:
        membro = self._membros.obter(emprestimo.membro_id)
        if membro is None:
            raise MembroNaoEncontradoError(emprestimo.membro_id)
        dias_atraso = emprestimo.dias_de_atraso(data_devolucao)
        return self._politica.calcular(membro.perfil, dias_atraso)
