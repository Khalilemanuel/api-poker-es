import pytest

from app.modules.usuarios import services
from app.modules.usuarios.schemas import Jogador


@pytest.fixture(autouse=True)
def reset_jogadores():
    services.jogadores.clear()
    services.jogadores.update(
        {
            10: Jogador(id=10, nome="Carlos Silva", email="carlos@poker.com", username="carlos_poker", avatar="avatar1.png", saldo=1500.0),
            20: Jogador(id=20, nome="Ana Souza", email="ana@poker.com", username="ana_poker", avatar="avatar2.png", saldo=2000.0),
        }
    )
    services._proximo_id = 100


def test_cadastro_jogador_com_sucesso(client):
    payload = {
        "nome": "Khalil Angelim",
        "email": "khalil@poker.com",
        "username": "khalil_pro",
        "senha": "SenhaSegura@123",
        "avatar": "avatar_khalil.png",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    dados = resposta.json()

    assert resposta.status_code == 201
    assert dados["sucesso"] is True
    assert dados["nome"] == "Khalil Angelim"
    assert dados["email"] == "khalil@poker.com"
    assert dados["username"] == "khalil_pro"
    assert dados["avatar"] == "avatar_khalil.png"
    assert dados["saldo"] == 1000.0
    assert dados["idJogador"] == 100
    assert 100 in services.jogadores


def test_cadastro_jogador_valores_padrao(client):
    payload = {
        "nome": "Novo Jogador",
        "email": "novo@poker.com",
        "username": "novo_player",
        "senha": "SenhaValida#456",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    dados = resposta.json()

    assert resposta.status_code == 201
    assert dados["sucesso"] is True
    assert dados["avatar"] == "avatar_padrao.png"
    assert dados["saldo"] == 1000.0


def test_cadastro_jogador_email_duplicado(client):
    payload = {
        "nome": "Outro Carlos",
        "email": "carlos@poker.com",
        "username": "outro_carlos",
        "senha": "SenhaValida!123",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    dados = resposta.json()

    assert resposta.status_code == 409
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "Já existe um jogador cadastrado com este e-mail."


def test_cadastro_jogador_username_duplicado(client):
    payload = {
        "nome": "Carlos Segundo",
        "email": "carlos2@poker.com",
        "username": "carlos_poker",
        "senha": "SenhaValida!123",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    dados = resposta.json()

    assert resposta.status_code == 409
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "Já existe um jogador cadastrado com este nome de usuário."


def test_cadastro_jogador_email_invalido(client):
    payload = {
        "nome": "Jogador Invalido",
        "email": "email-invalido-sem-arroba",
        "username": "jogador_inv",
        "senha": "SenhaValida!123",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    assert resposta.status_code == 422


def test_cadastro_jogador_senha_curta(client):
    payload = {
        "nome": "Jogador Senha Curta",
        "email": "curta@poker.com",
        "username": "senha_curta",
        "senha": "S@1",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    assert resposta.status_code == 422


def test_cadastro_jogador_senha_sem_maiuscula(client):
    payload = {
        "nome": "Jogador Sem Maiuscula",
        "email": "sem_maiuscula@poker.com",
        "username": "sem_maiuscula",
        "senha": "senhasegura@123",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    assert resposta.status_code == 422


def test_cadastro_jogador_senha_sem_numero(client):
    payload = {
        "nome": "Jogador Sem Numero",
        "email": "sem_numero@poker.com",
        "username": "sem_numero",
        "senha": "SenhaSemNumero!",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    assert resposta.status_code == 422


def test_cadastro_jogador_senha_sem_caractere_especial(client):
    payload = {
        "nome": "Jogador Sem Especial",
        "email": "sem_especial@poker.com",
        "username": "sem_especial",
        "senha": "SenhaSegura123",
    }

    resposta = client.post("/poker/cadastro", json=payload)
    assert resposta.status_code == 422


def test_cadastro_jogador_campos_faltando(client):
    resposta = client.post("/poker/cadastro", json={})
    assert resposta.status_code == 422


@pytest.mark.parametrize("nome", ["   ", " a "])
def test_cadastro_recusa_nome_vazio_ou_curto_depois_de_tirar_os_espacos(client, nome):
    payload = {"nome": nome, "email": "vazio@poker.com", "username": "nome_vazio", "senha": "SenhaSegura@123"}

    resposta = client.post("/poker/cadastro", json=payload)

    assert resposta.status_code == 422
    assert all(j.email != "vazio@poker.com" for j in services.jogadores.values())


def test_cadastro_tira_os_espacos_do_nome(client):
    payload = {"nome": "  Khalil Angelim  ", "email": "khalil@poker.com", "username": "khalil_pro", "senha": "SenhaSegura@123"}

    resposta = client.post("/poker/cadastro", json=payload)

    assert resposta.status_code == 201
    assert resposta.json()["nome"] == "Khalil Angelim"


def test_cadastro_ignora_saldo_escolhido_pelo_visitante(client):
    payload = {"nome": "Espertinho", "email": "esperto@poker.com", "username": "espertinho", "senha": "SenhaSegura@123", "saldo_inicial": 99999999}

    resposta = client.post("/poker/cadastro", json=payload)

    assert resposta.status_code == 201
    assert resposta.json()["saldo"] == 1000.0
    assert services.jogadores[resposta.json()["idJogador"]].saldo == 1000.0


def test_swagger_do_cadastro_anuncia_os_codigos_que_a_rota_devolve(client):
    respostas = client.get("/openapi.json").json()["paths"]["/poker/cadastro"]["post"]["responses"]

    assert set(respostas) == {"201", "409", "422"}
