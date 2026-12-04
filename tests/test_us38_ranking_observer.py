import pytest

from app.core.events import (
    EventoPartidaEncerrada,
    ObservadorPartidaEncerrada,
    PublicadorPartidaEncerrada,
    publicar_partida_encerrada,
)
from app.modules.estatisticas.observer import RankingObserver
from app.modules.estatisticas.services import resetar_ranking
from app.modules.lobby import services as lobby_services
from app.modules.lobby.schemas import Partida
from app.modules.motorpartida import services as motor_services
from app.modules.motorpartida.baralho import Baralho
from app.modules.motorpartida.cartas import Carta, Naipe, ValorCarta
from app.modules.motorpartida.distribuicao import MaoJogador
from app.modules.motorpartida.services import DistribuicaoPartida

MAPA_NAIPES = {
    "C": Naipe.COPAS,
    "O": Naipe.OUROS,
    "E": Naipe.ESPADAS,
    "P": Naipe.PAUS,
}


def carta(codigo: str) -> Carta:
    return Carta(valor=ValorCarta(codigo[:-1]), naipe=MAPA_NAIPES[codigo[-1]])


def criar_mao_jogador(id_jogador: int, c1: str, c2: str) -> MaoJogador:
    mao = MaoJogador(id_jogador)
    mao.receber_carta(carta(c1))
    mao.receber_carta(carta(c2))
    return mao


@pytest.fixture(autouse=True)
def resetar_estado_ranking_e_partidas():
    lobby_services.partidas.clear()
    lobby_services.partidas.update(
        {
            1: Partida(id=1, jogadores=[10, 11, 20], max_jogadores=6, id_criador=10),
            2: Partida(id=2, jogadores=[10, 20], max_jogadores=6, id_criador=10),
        }
    )
    motor_services.distribuicoes.clear()
    resetar_ranking()
    yield
    resetar_ranking()


def test_ranking_inicialmente_vazio(client):
    resposta = client.get("/poker/ranking")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_observer_atualiza_ranking_automaticamente_ao_encerrar_partida(client):
    lobby_services.partidas[1].iniciada = True
    motor_services.distribuicoes[1] = DistribuicaoPartida(
        numero_mao=1,
        baralho=Baralho(),
        maos={
            10: criar_mao_jogador(10, "AC", "AO"),
            11: criar_mao_jogador(11, "KC", "KO"),
            20: criar_mao_jogador(20, "2C", "7O"),
        },
        cartas_comunitarias=[carta(c) for c in ("AE", "KP", "5C", "8O", "9E")],
    )

    resp_vencedor = client.post("/poker/1/vencedor")
    assert resp_vencedor.status_code == 200
    pontos_esperados = resp_vencedor.json()["pontosVencedor"]

    resp_ranking = client.get("/poker/ranking")
    assert resp_ranking.status_code == 200
    ranking = resp_ranking.json()

    assert len(ranking) == 3

    primeiro = ranking[0]
    assert primeiro["posicao"] == 1
    assert primeiro["idJogador"] == 10
    assert primeiro["nome"] == "Carlos Silva"
    assert primeiro["username"] == "carlos_poker"
    assert primeiro["vitorias"] == 1
    assert primeiro["empates"] == 0
    assert primeiro["partidasJogadas"] == 1
    assert primeiro["taxaVitoria"] == 100.0
    assert primeiro["pontosAcumulados"] == pontos_esperados
    assert primeiro["ultimaJogadaVencedora"] == "Trinca"

    assert [item["idJogador"] for item in ranking[1:]] == [11, 20]
    assert ranking[1]["nome"] == "Jogador 11"
    assert ranking[1]["username"] is None
    assert ranking[2]["nome"] == "Ana Souza"
    assert ranking[2]["username"] == "ana_poker"
    assert all(item["vitorias"] == 0 and item["partidasJogadas"] == 1 for item in ranking[1:])


def test_ranking_ordena_por_vitorias_pontos_taxa_e_id(client):
    publicar_partida_encerrada(
        EventoPartidaEncerrada(
            id_partida=1,
            numero_mao=1,
            vencedores=[10],
            jogadores=[10, 20, 30, 40],
            jogada_vencedora="Full House",
            pontos_vencedor=7_000_000,
        )
    )
    publicar_partida_encerrada(
        EventoPartidaEncerrada(
            id_partida=1,
            numero_mao=2,
            vencedores=[10],
            jogadores=[10, 20],
            jogada_vencedora="Par",
            pontos_vencedor=2_000_000,
        )
    )
    publicar_partida_encerrada(
        EventoPartidaEncerrada(
            id_partida=2,
            numero_mao=1,
            vencedores=[20],
            jogadores=[20, 30],
            jogada_vencedora="Quadra",
            pontos_vencedor=8_000_000,
        )
    )
    publicar_partida_encerrada(
        EventoPartidaEncerrada(
            id_partida=3,
            numero_mao=1,
            vencedores=[30],
            jogadores=[30, 40],
            jogada_vencedora="Flush",
            pontos_vencedor=6_000_000,
        )
    )
    publicar_partida_encerrada(
        EventoPartidaEncerrada(
            id_partida=4,
            numero_mao=1,
            vencedores=[50],
            jogadores=[50],
            jogada_vencedora="Flush",
            pontos_vencedor=6_000_000,
        )
    )

    resposta = client.get("/poker/ranking")
    assert resposta.status_code == 200
    ranking = resposta.json()

    assert [item["idJogador"] for item in ranking] == [10, 20, 50, 30, 40]
    assert [item["posicao"] for item in ranking] == [1, 2, 3, 4, 5]
    assert ranking[0]["vitorias"] == 2
    assert ranking[0]["pontosAcumulados"] == 9_000_000
    assert ranking[1]["vitorias"] == 1
    assert ranking[1]["pontosAcumulados"] == 8_000_000
    assert ranking[2]["taxaVitoria"] == 100.0
    assert ranking[3]["taxaVitoria"] == 33.33


def test_ranking_contabiliza_empate_na_mesa(client):
    lobby_services.partidas[2].iniciada = True
    motor_services.distribuicoes[2] = DistribuicaoPartida(
        numero_mao=1,
        baralho=Baralho(),
        maos={
            10: criar_mao_jogador(10, "2C", "3O"),
            20: criar_mao_jogador(20, "2E", "3P"),
        },
        cartas_comunitarias=[carta(c) for c in ("10C", "JC", "QC", "KC", "AC")],
    )

    resp_vencedor = client.post("/poker/2/vencedor")
    assert resp_vencedor.status_code == 200
    assert resp_vencedor.json()["empate"] is True

    resp_ranking = client.get("/poker/ranking")
    assert resp_ranking.status_code == 200
    ranking = resp_ranking.json()

    assert len(ranking) == 2
    assert [item["idJogador"] for item in ranking] == [10, 20]
    for item in ranking:
        assert item["vitorias"] == 1
        assert item["empates"] == 1
        assert item["partidasJogadas"] == 1
        assert item["taxaVitoria"] == 100.0
        assert item["ultimaJogadaVencedora"] == "Royal Flush"


def test_ranking_respeita_parametro_limite(client):
    publicar_partida_encerrada(
        EventoPartidaEncerrada(
            id_partida=1,
            numero_mao=1,
            vencedores=[10],
            jogadores=[10, 20, 30],
            jogada_vencedora="Sequência",
            pontos_vencedor=5_000_000,
        )
    )

    resp_top2 = client.get("/poker/ranking?limite=2")
    assert resp_top2.status_code == 200
    assert [item["idJogador"] for item in resp_top2.json()] == [10, 20]

    resp_invalido = client.get("/poker/ranking?limite=0")
    assert resp_invalido.status_code == 422


def test_padrao_observer_registro_remocao_e_multiplos_observadores():
    class ObservadorAuditoria(ObservadorPartidaEncerrada):
        def __init__(self) -> None:
            self.eventos: list[EventoPartidaEncerrada] = []

        def atualizar(self, evento: EventoPartidaEncerrada) -> None:
            self.eventos.append(evento)

    publicador = PublicadorPartidaEncerrada()
    ranking_obs = RankingObserver()
    auditoria_obs = ObservadorAuditoria()

    publicador.registrar(ranking_obs)
    publicador.registrar(ranking_obs)
    publicador.registrar(auditoria_obs)
    assert len(publicador.ouvintes) == 2

    evento = EventoPartidaEncerrada(
        id_partida=7,
        numero_mao=1,
        vencedores=[10, 10],
        jogadores=[10, 10, 20],
        jogada_vencedora="Trinca",
        pontos_vencedor=4_000_000,
    )
    publicador.notificar(evento)

    assert len(auditoria_obs.eventos) == 1
    estatistica_10 = ranking_obs.obter_estatistica_jogador(10)
    assert estatistica_10 is not None
    assert estatistica_10.partidas_jogadas == 1
    assert estatistica_10.vitorias == 1
    assert estatistica_10.empates == 0

    publicador.remover(auditoria_obs)
    publicador.notificar(evento)

    assert len(auditoria_obs.eventos) == 1
    assert ranking_obs.obter_estatistica_jogador(10).vitorias == 2
