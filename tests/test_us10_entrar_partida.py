import pytest

from app.modules.lobby import services
from app.modules.lobby.schemas import Partida
from app.modules.usuarios import services as usuarios_services
from app.modules.usuarios.schemas import Jogador


@pytest.fixture(autouse=True)
def reset_partidas():
    services.partidas.clear()
    services.partidas.update(
        {
            1: Partida(id=1, jogadores=[], max_jogadores=6, iniciada=False),
            2: Partida(id=2, jogadores=[10, 11], max_jogadores=2, iniciada=False),
            3: Partida(id=3, jogadores=[20, 21], max_jogadores=6, iniciada=True),
        }
    )
    usuarios_services.jogadores.clear()
    usuarios_services.jogadores.update(
        {
            10: Jogador(
                id=10,
                nome="Carlos Silva",
                email="carlos@poker.com",
                username="carlos_poker",
                avatar="avatar1.png",
                saldo=1500.0,
            ),
            20: Jogador(
                id=20,
                nome="Ana Souza",
                email="ana@poker.com",
                username="ana_poker",
                avatar="avatar2.png",
                saldo=2000.0,
            ),
            30: Jogador(
                id=30,
                nome="Bruno Lima",
                email="bruno@poker.com",
                username="bruno_poker",
                avatar="avatar3.png",
                saldo=1000.0,
                ativo=False,
            ),
        }
    )
    usuarios_services._proximo_id = 100


def test_entrar_partida_com_sucesso(client):
    resposta = client.post("/poker/1/entrar?idJogador=20")
    dados = resposta.json()

    assert resposta.status_code == 200
    assert dados["sucesso"] is True
    assert dados["idPartida"] == 1
    assert dados["idJogador"] == 20
    assert 20 in services.partidas[1].jogadores


def test_entrar_partida_mesa_cheia(client):
    resposta = client.post("/poker/2/entrar?idJogador=20")
    dados = resposta.json()

    assert resposta.status_code == 409
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "A mesa está cheia."


def test_entrar_partida_ja_iniciada(client):
    resposta = client.post("/poker/3/entrar?idJogador=10")
    dados = resposta.json()

    assert resposta.status_code == 409
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "A partida já foi iniciada."


def test_entrar_partida_inexistente(client):
    resposta = client.post("/poker/999/entrar?idJogador=20")
    dados = resposta.json()

    assert resposta.status_code == 404
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "Partida não encontrada."


def test_entrar_partida_jogador_inexistente(client):
    resposta = client.post("/poker/1/entrar?idJogador=999")
    dados = resposta.json()

    assert resposta.status_code == 404
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "Jogador não encontrado."


def test_entrar_partida_jogador_desativado(client):
    resposta = client.post("/poker/1/entrar?idJogador=30")
    dados = resposta.json()

    assert resposta.status_code == 403
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "Esta conta está desativada."


def test_entrar_partida_jogador_duplicado(client):
    resposta = client.post("/poker/2/entrar?idJogador=10")
    dados = resposta.json()

    assert resposta.status_code == 409
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "O jogador já está nesta partida."


def test_entrar_partida_sem_id_jogador(client):
    resposta = client.post("/poker/1/entrar")
    assert resposta.status_code == 422


def test_partidas_exemplo_nao_iniciam_travadas_sem_cartas(client):
    services.partidas.clear()
    services.partidas.update(services.criar_partidas_exemplo())

    assert all(not partida.iniciada for partida in services.partidas.values())

    inicio = client.post("/poker/2/iniciar?idJogador=10")
    assert inicio.status_code == 200

    vencedor = client.post("/poker/2/vencedor")
    assert vencedor.status_code == 200
    assert services.partidas[2].iniciada is False


def test_partidas_exemplo_so_tem_jogadores_cadastrados():
    exemplo = services.criar_partidas_exemplo()

    for partida in exemplo.values():
        assert all(id_jogador in usuarios_services.jogadores for id_jogador in partida.jogadores)
        assert partida.id_criador is None or partida.id_criador in partida.jogadores


def test_exemplo_do_swagger_para_entrar_funciona(client):
    services.partidas.clear()
    services.partidas.update(services.criar_partidas_exemplo())

    resposta = client.post("/poker/1/entrar?idJogador=20")

    assert resposta.status_code == 200
    assert resposta.json()["sucesso"] is True
