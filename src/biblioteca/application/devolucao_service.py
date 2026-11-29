from datetime import date

from biblioteca.application.calculadora_multa import CalculadoraDeMulta
from biblioteca.application.ports import EmprestimoRepository, PublicadorDeEventos
from biblioteca.domain.errors import EmprestimoNaoEncontradoError
from biblioteca.domain.events import LivroDevolvido
from biblioteca.domain.models import Emprestimo


class DevolucaoService:
    """Caso de uso: devolver um livro, cobrar multa e avisar quem espera."""

    def __init__(
        self,
        emprestimos: EmprestimoRepository,
        multas: CalculadoraDeMulta,
        publicador: PublicadorDeEventos,
    ) -> None:
        self._emprestimos = emprestimos
        self._multas = multas
        self._publicador = publicador

    def devolver(self, emprestimo_id: int, hoje: date) -> Emprestimo:
        emprestimo = self._emprestimos.obter(emprestimo_id)
        if emprestimo is None:
            raise EmprestimoNaoEncontradoError(emprestimo_id)
        multa = self._multas.calcular(emprestimo, hoje)
        emprestimo.registrar_devolucao(hoje, multa)
        self._emprestimos.salvar(emprestimo)
        self._publicador.publicar(LivroDevolvido(livro_id=emprestimo.livro_id))
        return emprestimo
