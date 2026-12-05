import pytest

from app.core.facade import PokerFacade
from app.modules.autenticacao.sessao import GerenciadorSessao
from app.modules.estatisticas import services as estatisticas_services
from app.modules.lobby import services as lobby_services
from app.modules.lobby.schemas import Partida
from app.modules.motorpartida import services as motor_services
from app.modules.usuarios import services as usuarios_services
from app.modules.usuarios.schemas import CadastroJogadorRequest, Jogador


@pytest.fixture(autouse=True)
def reset_estado():
    lobby_services.partidas.clear()
    lobby_services.partidas.update(
        {
            1: Partida(id=1, jogadores=[], max_jogadores=6, iniciada=False),
            2: Partida(id=2, jogadores=[10, 11], max_jogadores=2, iniciada=False, id_criador=10),
            3: Partida(id=3, jogadores=[20, 21], max_jogadores=6, iniciada=True, id_criador=20),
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
        }
    )
    usuarios_services._proximo_id = 100
    motor_services.distribuicoes.clear()
    GerenciadorSessao.reiniciar()
    estatisticas_services.resetar_ranking()


def test_sair_partida_com_sucesso(client):
    resposta = client.post("/poker/2/sair?idJogador=11")
    dados = resposta.json()

    assert resposta.status_code == 200
    assert dados["sucesso"] is True
    assert dados["idPartida"] == 2
    assert dados["idJogador"] == 11
    assert 11 not in lobby_services.partidas[2].jogadores


def test_sair_partida_libera_vaga_na_mesa(client):
    saida = client.post("/poker/2/sair?idJogador=11")
    entrada = client.post("/poker/2/entrar?idJogador=20")

    assert saida.status_code == 200
    assert entrada.status_code == 200
    assert lobby_services.partidas[2].jogadores == [10, 20]


def test_sair_partida_inexistente(client):
    resposta = client.post("/poker/999/sair?idJogador=10")
    dados = resposta.json()

    assert resposta.status_code == 404
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "Partida não encontrada."


def test_sair_partida_jogador_fora_da_mesa(client):
    resposta = client.post("/poker/2/sair?idJogador=99")
    dados = resposta.json()

    assert resposta.status_code == 409
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "O jogador não está nesta partida."


def test_sair_partida_ja_iniciada(client):
    resposta = client.post("/poker/3/sair?idJogador=20")
    dados = resposta.json()

    assert resposta.status_code == 409
    assert dados["sucesso"] is False
    assert dados["mensagem"] == "A partida já foi iniciada."


def test_sair_partida_sem_id_jogador(client):
    resposta = client.post("/poker/2/sair")
    assert resposta.status_code == 422


def test_criador_saindo_transfere_lideranca_para_proximo_da_fila(client):
    saida = client.post("/poker/2/sair?idJogador=10")
    assert saida.status_code == 200
    assert lobby_services.partidas[2].id_criador == 11

    client.post("/poker/2/entrar?idJogador=20")
    inicio = client.post("/poker/2/iniciar?idJogador=11")
    assert inicio.status_code == 200


def test_mesa_esvaziada_define_novo_criador_ao_entrar_primeiro_jogador(client):
    client.post("/poker/2/sair?idJogador=10")
    client.post("/poker/2/sair?idJogador=11")
    assert lobby_services.partidas[2].id_criador is None

    client.post("/poker/2/entrar?idJogador=20")
    client.post("/poker/2/entrar?idJogador=10")
    assert lobby_services.partidas[2].id_criador == 20

    inicio = client.post("/poker/2/iniciar?idJogador=20")
    assert inicio.status_code == 200


def test_partida_1_sem_criador_inicial_pode_ser_iniciada_pelo_primeiro_que_entrar(client):
    client.post("/poker/1/entrar?idJogador=10")
    client.post("/poker/1/entrar?idJogador=20")
    assert lobby_services.partidas[1].id_criador == 10

    inicio = client.post("/poker/1/iniciar?idJogador=10")
    assert inicio.status_code == 200


def test_fachada_listar_partidas_abertas_equivale_ao_servico():
    fachada = PokerFacade()

    assert fachada.listar_partidas_abertas() == lobby_services.listar_partidas_abertas()
    assert fachada.listar_partidas_abertas(apenas_com_vagas=True) == lobby_services.listar_partidas_abertas(
        apenas_com_vagas=True
    )


def test_fachada_entrar_e_sair_partida():
    fachada = PokerFacade()

    entrada = fachada.entrar_partida(id_partida=1, id_jogador=10)
    assert entrada.sucesso is True
    assert 10 in lobby_services.partidas[1].jogadores

    saida = fachada.sair_partida(id_partida=1, id_jogador=10)
    assert saida.sucesso is True
    assert 10 not in lobby_services.partidas[1].jogadores


def test_fachada_cadastrar_login_e_logout():
    fachada = PokerFacade()
    dados = CadastroJogadorRequest(
        nome="Vitor Leite",
        email="vitor@poker.com",
        username="vitor_poker",
        senha="Senha@123",
    )

    cadastro = fachada.cadastrar_jogador(dados)
    assert cadastro.sucesso is True

    login = fachada.fazer_login("vitor@poker.com", "Senha@123")
    assert login.sucesso is True
    assert login.idJogador == cadastro.idJogador

    logout = fachada.fazer_logout(login.token)
    assert logout.sucesso is True
    assert not GerenciadorSessao.obter_instancia().sessao_ativa(login.token)


def test_fachada_iniciar_apurar_vencedor_e_ranking():
    fachada = PokerFacade()

    inicio = fachada.iniciar_partida(id_partida=2, id_jogador=10)
    assert inicio.sucesso is True
    assert inicio.numeroMao == 1
    assert len(inicio.suasCartas) == 2
    assert lobby_services.partidas[2].iniciada is True

    vencedor = fachada.apurar_vencedor_partida(id_partida=2)
    assert vencedor.sucesso is True
    assert lobby_services.partidas[2].iniciada is False

    assert fachada.listar_ranking() == estatisticas_services.listar_ranking()
