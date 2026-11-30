from decimal import Decimal


def _criar_livro_e_membro(cliente):
    livro = cliente.post("/livros", json={"titulo": "Clean Code", "autor": "Martin"})
    membro = cliente.post("/membros", json={"nome": "Ana", "perfil": "aluno"})
    return livro.json()["id"], membro.json()["id"]


def test_cadastra_e_lista_livros(cliente):
    resposta = cliente.post(
        "/livros", json={"titulo": "Refactoring", "autor": "Fowler"}
    )

    assert resposta.status_code == 201
    assert cliente.get("/livros").json()[0]["titulo"] == "Refactoring"


def test_rejeita_livro_sem_titulo(cliente):
    resposta = cliente.post("/livros", json={"titulo": "", "autor": "Fowler"})

    assert resposta.status_code == 422


def test_empresta_e_devolve_no_prazo_sem_multa(cliente):
    livro_id, membro_id = _criar_livro_e_membro(cliente)

    emprestimo = cliente.post(
        "/emprestimos", json={"livro_id": livro_id, "membro_id": membro_id}
    )
    devolucao = cliente.post(f"/emprestimos/{emprestimo.json()['id']}/devolucao")

    assert emprestimo.status_code == 201
    assert devolucao.status_code == 200
    assert Decimal(devolucao.json()["multa"]) == 0


def test_nao_empresta_livro_ja_emprestado(cliente):
    livro_id, membro_id = _criar_livro_e_membro(cliente)
    dados = {"livro_id": livro_id, "membro_id": membro_id}
    cliente.post("/emprestimos", json=dados)

    resposta = cliente.post("/emprestimos", json=dados)

    assert resposta.status_code == 409
    assert resposta.json()["erro"] == "LivroIndisponivelError"


def test_devolucao_inexistente_retorna_404(cliente):
    resposta = cliente.post("/emprestimos/999/devolucao")

    assert resposta.status_code == 404


def test_reserva_so_vale_para_livro_emprestado(cliente):
    livro_id, membro_id = _criar_livro_e_membro(cliente)
    dados = {"livro_id": livro_id, "membro_id": membro_id}

    antes = cliente.post("/reservas", json=dados)
    cliente.post("/emprestimos", json=dados)
    depois = cliente.post("/reservas", json=dados)

    assert antes.status_code == 409
    assert depois.status_code == 201
