import sqlite3
import threading
from datetime import date
from decimal import Decimal

from biblioteca.domain.models import Emprestimo, Livro, Membro, PerfilMembro, Reserva

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS livros (
    id INTEGER PRIMARY KEY,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS membros (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,


    perfil TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS emprestimos (
    id INTEGER PRIMARY KEY,
    livro_id INTEGER NOT NULL REFERENCES livros (id),
    membro_id INTEGER NOT NULL REFERENCES membros (id),
    data_emprestimo TEXT NOT NULL,
    data_prevista TEXT NOT NULL,
    data_devolucao TEXT,
    multa TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reservas (
    id INTEGER PRIMARY KEY,
    livro_id INTEGER NOT NULL REFERENCES livros (id),
    membro_id INTEGER NOT NULL REFERENCES membros (id)
);
-- O banco garante que um livro nunca tem dois empréstimos ativos ao mesmo tempo.
CREATE UNIQUE INDEX IF NOT EXISTS ux_emprestimo_ativo
    ON emprestimos (livro_id) WHERE data_devolucao IS NULL;
"""

_COLUNAS_EMPRESTIMO = (
    "id, livro_id, membro_id, data_emprestimo, data_prevista, data_devolucao, multa"
)


class BancoSqlite:
    """Conexão única, protegida por trava, compartilhada pelos repositórios."""

    def __init__(self, caminho: str = ":memory:") -> None:
        self._conexao = sqlite3.connect(caminho, check_same_thread=False)
        self._conexao.row_factory = sqlite3.Row
        self._conexao.execute("PRAGMA foreign_keys = ON")
        self._conexao.executescript(_ESQUEMA)
        self._trava = threading.RLock()

    def executar(self, sql: str, parametros: tuple = ()) -> None:
        with self._trava, self._conexao:
            self._conexao.execute(sql, parametros)

    def consultar(self, sql: str, parametros: tuple = ()) -> list[sqlite3.Row]:
        with self._trava:
            return self._conexao.execute(sql, parametros).fetchall()

    def proximo_id(self, tabela: str) -> int:
        sql = f"SELECT COALESCE(MAX(id), 0) + 1 AS proximo FROM {tabela}"
        return self.consultar(sql)[0]["proximo"]


def _para_livro(linha: sqlite3.Row) -> Livro:
    return Livro(id=linha["id"], titulo=linha["titulo"], autor=linha["autor"])


def _para_membro(linha: sqlite3.Row) -> Membro:
    return Membro(
        id=linha["id"], nome=linha["nome"], perfil=PerfilMembro(linha["perfil"])
    )


def _para_emprestimo(linha: sqlite3.Row) -> Emprestimo:
    devolucao = linha["data_devolucao"]
    return Emprestimo(
        id=linha["id"],
        livro_id=linha["livro_id"],
        membro_id=linha["membro_id"],
        data_emprestimo=date.fromisoformat(linha["data_emprestimo"]),
        data_prevista=date.fromisoformat(linha["data_prevista"]),
        data_devolucao=date.fromisoformat(devolucao) if devolucao else None,
        multa=Decimal(linha["multa"]),
    )


def _para_reserva(linha: sqlite3.Row) -> Reserva:
    return Reserva(
        id=linha["id"], livro_id=linha["livro_id"], membro_id=linha["membro_id"]
    )


class LivrosSqlite:
    def __init__(self, banco: BancoSqlite) -> None:
        self._banco = banco

    def proximo_id(self) -> int:
        return self._banco.proximo_id("livros")

    def obter(self, livro_id: int) -> Livro | None:
        linhas = self._banco.consultar(
            "SELECT id, titulo, autor FROM livros WHERE id = ?", (livro_id,)
        )
        return _para_livro(linhas[0]) if linhas else None

    def listar(self) -> list[Livro]:
        linhas = self._banco.consultar(
            "SELECT id, titulo, autor FROM livros ORDER BY id"
        )
        return [_para_livro(linha) for linha in linhas]

    def salvar(self, livro: Livro) -> None:
        self._banco.executar(
            "INSERT OR REPLACE INTO livros (id, titulo, autor) VALUES (?, ?, ?)",
            (livro.id, livro.titulo, livro.autor),
        )


class MembrosSqlite:
    def __init__(self, banco: BancoSqlite) -> None:
        self._banco = banco

    def proximo_id(self) -> int:
        return self._banco.proximo_id("membros")

    def obter(self, membro_id: int) -> Membro | None:
        linhas = self._banco.consultar(
            "SELECT id, nome, perfil FROM membros WHERE id = ?", (membro_id,)
        )
        return _para_membro(linhas[0]) if linhas else None

    def listar(self) -> list[Membro]:
        linhas = self._banco.consultar(
            "SELECT id, nome, perfil FROM membros ORDER BY id"
        )
        return [_para_membro(linha) for linha in linhas]

    def salvar(self, membro: Membro) -> None:
        self._banco.executar(
            "INSERT OR REPLACE INTO membros (id, nome, perfil) VALUES (?, ?, ?)",
            (membro.id, membro.nome, membro.perfil.value),
        )


class EmprestimosSqlite:
    def __init__(self, banco: BancoSqlite) -> None:
        self._banco = banco

    def proximo_id(self) -> int:
        return self._banco.proximo_id("emprestimos")

    def obter(self, emprestimo_id: int) -> Emprestimo | None:
        linhas = self._banco.consultar(
            f"SELECT {_COLUNAS_EMPRESTIMO} FROM emprestimos WHERE id = ?",
            (emprestimo_id,),
        )
        return _para_emprestimo(linhas[0]) if linhas else None

    def ativo_do_livro(self, livro_id: int) -> Emprestimo | None:
        linhas = self._banco.consultar(
            f"SELECT {_COLUNAS_EMPRESTIMO} FROM emprestimos "
            "WHERE livro_id = ? AND data_devolucao IS NULL",
            (livro_id,),
        )
        return _para_emprestimo(linhas[0]) if linhas else None

    def salvar(self, emprestimo: Emprestimo) -> None:
        devolucao = emprestimo.data_devolucao
        # Upsert só por id: um conflito no índice de empréstimo ativo gera erro.
        self._banco.executar(
            f"INSERT INTO emprestimos ({_COLUNAS_EMPRESTIMO}) "
            "VALUES (?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT (id) DO UPDATE SET "
            "data_devolucao = excluded.data_devolucao, multa = excluded.multa",
            (
                emprestimo.id,
                emprestimo.livro_id,
                emprestimo.membro_id,
                emprestimo.data_emprestimo.isoformat(),
                emprestimo.data_prevista.isoformat(),
                devolucao.isoformat() if devolucao else None,
                str(emprestimo.multa),
            ),
        )


class ReservasSqlite:
    def __init__(self, banco: BancoSqlite) -> None:
        self._banco = banco

    def proximo_id(self) -> int:
        return self._banco.proximo_id("reservas")

    def salvar(self, reserva: Reserva) -> None:
        self._banco.executar(
            "INSERT OR REPLACE INTO reservas (id, livro_id, membro_id) "
            "VALUES (?, ?, ?)",
            (reserva.id, reserva.livro_id, reserva.membro_id),
        )

    def primeira_da_fila(self, livro_id: int) -> Reserva | None:
        linhas = self._banco.consultar(
            "SELECT id, livro_id, membro_id FROM reservas "
            "WHERE livro_id = ? ORDER BY id LIMIT 1",
            (livro_id,),
        )
        return _para_reserva(linhas[0]) if linhas else None

    def remover(self, reserva_id: int) -> None:
        self._banco.executar("DELETE FROM reservas WHERE id = ?", (reserva_id,))
