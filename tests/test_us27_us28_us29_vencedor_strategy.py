import pytest

from app.core.events import (
    EventoPartidaEncerrada,
    limpar_ouvintes_partida_encerrada,
    registrar_ouvinte_partida_encerrada,
    remover_ouvinte_partida_encerrada,
)
from app.modules.lobby import services as lobby_services
from app.modules.lobby.schemas import Partida
from app.modules.motorpartida import services as motor_services
from app.modules.motorpartida.avaliador import AvaliadorForcaMao
from app.modules.motorpartida.baralho import Baralho
from app.modules.motorpartida.cartas import Carta, Naipe, ValorCarta
from app.modules.motorpartida.distribuicao import MaoJogador
from app.modules.motorpartida.estrategias import (
    CartaAltaStrategy,
    CategoriaMao,
    DoisParesStrategy,
    FlushStrategy,
    FullHouseStrategy,
    ParStrategy,
    QuadraStrategy,
    RoyalFlushStrategy,
    SequenciaStrategy,
    StraightFlushStrategy,
    TrincaStrategy,
)
from app.modules.motorpartida.services import DistribuicaoPartida

MAPA_NAIPES = {
    "C": Naipe.COPAS,
    "O": Naipe.OUROS,
    "E": Naipe.ESPADAS,
    "P": Naipe.PAUS,
}


def carta(codigo: str) -> Carta:
    valor_str, naipe_char = codigo[:-1], codigo[-1]
    return Carta(valor=ValorCarta(valor_str), naipe=MAPA_NAIPES[naipe_char])


def mao(*codigos: str) -> list[Carta]:
    return [carta(codigo) for codigo in codigos]


@pytest.fixture(autouse=True)
def resetar_estado_partidas():
    lobby_services.partidas.clear()
    lobby_services.partidas.update(
        {
            1: Partida(id=1, jogadores=[10, 11, 12], max_jogadores=6, id_criador=10),
            2: Partida(id=2, jogadores=[20, 21], max_jogadores=6, iniciada=False, id_criador=20),
            3: Partida(id=3, jogadores=[30, 31], max_jogadores=6, iniciada=True, id_criador=30),
        }
    )
    motor_services.distribuicoes.clear()
    limpar_ouvintes_partida_encerrada()
    yield
    limpar_ouvintes_partida_encerrada()


def criar_mao_jogador(id_jogador: int, c1: str, c2: str) -> MaoJogador:
    m = MaoJogador(id_jogador)
    m.receber_carta(carta(c1))
    m.receber_carta(carta(c2))
    return m


def test_strategy_royal_flush():
    avaliador = AvaliadorForcaMao(estrategia=RoyalFlushStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("10E", "JE", "QE", "KE", "AE"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.ROYAL_FLUSH
    assert resultado.nome_jogada == "Royal Flush"
    assert avaliador.avaliar_com_estrategia(mao("9E", "10E", "JE", "QE", "KE")) is None


def test_strategy_straight_flush_incluindo_as_baixo():
    avaliador = AvaliadorForcaMao(estrategia=StraightFlushStrategy())
    sf_nove = avaliador.avaliar_com_estrategia(mao("5C", "6C", "7C", "8C", "9C"))
    sf_roda = avaliador.avaliar_com_estrategia(mao("AO", "2O", "3O", "4O", "5O"))

    assert sf_nove is not None
    assert sf_roda is not None
    assert sf_nove.categoria == CategoriaMao.STRAIGHT_FLUSH
    assert sf_roda.desempate == (5,)
    assert sf_nove.pontos > sf_roda.pontos
    assert avaliador.avaliar_com_estrategia(mao("10C", "JC", "QC", "KC", "AC")) is None


def test_strategy_quadra():
    avaliador = AvaliadorForcaMao(estrategia=QuadraStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("KC", "KO", "KE", "KP", "AC"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.QUADRA
    assert resultado.desempate == (13, 14)
    assert avaliador.avaliar_com_estrategia(mao("KC", "KO", "KE", "AC", "AO")) is None


def test_strategy_full_house():
    avaliador = AvaliadorForcaMao(estrategia=FullHouseStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("9C", "9O", "9E", "AC", "AO"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.FULL_HOUSE
    assert resultado.desempate == (9, 14)


def test_strategy_flush():
    avaliador = AvaliadorForcaMao(estrategia=FlushStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("AP", "JP", "9P", "6P", "2P"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.FLUSH
    assert resultado.desempate == (14, 11, 9, 6, 2)
    assert avaliador.avaliar_com_estrategia(mao("5P", "6P", "7P", "8P", "9P")) is None


def test_strategy_sequencia_alta_baixa_e_wrap_invalido():
    avaliador = AvaliadorForcaMao(estrategia=SequenciaStrategy())
    seq_seis = avaliador.avaliar_com_estrategia(mao("2C", "3O", "4E", "5P", "6C"))
    seq_roda = avaliador.avaliar_com_estrategia(mao("AC", "2O", "3E", "4P", "5C"))
    wrap_invalido = avaliador.avaliar_com_estrategia(mao("QC", "KO", "AE", "2P", "3C"))

    assert seq_seis is not None
    assert seq_roda is not None
    assert seq_seis.categoria == CategoriaMao.SEQUENCIA
    assert seq_seis.pontos > seq_roda.pontos
    assert wrap_invalido is None


def test_strategy_trinca():
    avaliador = AvaliadorForcaMao(estrategia=TrincaStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("8C", "8O", "8E", "AP", "5C"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.TRINCA
    assert resultado.desempate == (8, 14, 5)


def test_strategy_dois_pares():
    avaliador = AvaliadorForcaMao(estrategia=DoisParesStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("JC", "JO", "4E", "4P", "AC"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.DOIS_PARES
    assert resultado.desempate == (11, 4, 14)


def test_strategy_um_par():
    avaliador = AvaliadorForcaMao(estrategia=ParStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("7C", "7O", "AE", "KP", "3C"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.UM_PAR
    assert resultado.desempate == (7, 14, 13, 3)


def test_strategy_carta_alta():
    avaliador = AvaliadorForcaMao(estrategia=CartaAltaStrategy())
    resultado = avaliador.avaliar_com_estrategia(mao("AC", "QO", "9E", "6P", "2C"))

    assert resultado is not None
    assert resultado.categoria == CategoriaMao.CARTA_ALTA
    assert resultado.desempate == (14, 12, 9, 6, 2)


def test_troca_dinamica_de_estrategia_no_contexto():
    avaliador = AvaliadorForcaMao(estrategia=RoyalFlushStrategy())
    cartas = mao("7C", "7O", "AE", "KP", "3C")

    assert avaliador.avaliar_com_estrategia(cartas) is None

    avaliador.definir_estrategia(ParStrategy())
    assert avaliador.estrategia_ativa.categoria == CategoriaMao.UM_PAR
    resultado = avaliador.avaliar_com_estrategia(cartas)
    assert resultado is not None
    assert resultado.nome_jogada == "Um Par"


def test_hierarquia_completa_de_pontos_das_dez_combinacoes():
    avaliador = AvaliadorForcaMao()
    maos_em_ordem_crescente = [
        mao("AC", "KO", "9E", "6P", "2C"),
        mao("2C", "2O", "5E", "8P", "JC"),
        mao("3C", "3O", "6E", "6P", "9C"),
        mao("4C", "4O", "4E", "8P", "JC"),
        mao("AC", "2O", "3E", "4P", "5C"),
        mao("2P", "5P", "7P", "9P", "JP"),
        mao("5C", "5O", "5E", "2P", "2C"),
        mao("6C", "6O", "6E", "6P", "2C"),
        mao("AO", "2O", "3O", "4O", "5O"),
        mao("10E", "JE", "QE", "KE", "AE"),
    ]

    pontuacoes = [avaliador.avaliar_melhor_mao(cartas).pontos for cartas in maos_em_ordem_crescente]
    assert pontuacoes == sorted(pontuacoes)
    assert len(set(pontuacoes)) == 10


def test_sete_cartas_encontra_straight_flush_oculto_em_flush_maior():
    avaliador = AvaliadorForcaMao()
    resultado = avaliador.avaliar_melhor_mao(mao("AE", "KP", "9E", "8E", "7E", "6E", "5E"))

    assert resultado.categoria == CategoriaMao.STRAIGHT_FLUSH
    assert resultado.desempate == (9,)


def test_sete_cartas_escolhe_melhor_full_house_entre_duas_trincas():
    avaliador = AvaliadorForcaMao()
    resultado = avaliador.avaliar_melhor_mao(mao("KC", "KO", "KE", "9P", "9C", "9O", "2E"))

    assert resultado.categoria == CategoriaMao.FULL_HOUSE
    assert resultado.desempate == (13, 9)


def test_sete_cartas_escolhe_melhor_dois_pares_e_kicker_entre_tres_pares():
    avaliador = AvaliadorForcaMao()
    resultado = avaliador.avaliar_melhor_mao(mao("AC", "AO", "JE", "JP", "5C", "5O", "KE"))

    assert resultado.categoria == CategoriaMao.DOIS_PARES
    assert resultado.desempate == (14, 11, 13)


def test_desempate_por_kicker_em_um_par():
    avaliador = AvaliadorForcaMao()
    comunitarias = mao("AC", "KO", "9E", "4P", "2C")
    rodada = avaliador.determinar_vencedores(
        maos_jogadores={
            10: mao("AO", "QC"),
            11: mao("AE", "JC"),
        },
        cartas_comunitarias=comunitarias,
    )

    assert rodada.empate is False
    assert rodada.vencedores == (10,)
    assert rodada.jogada_vencedora == "Um Par"


def test_empate_exato_split_pot():
    avaliador = AvaliadorForcaMao()
    comunitarias = mao("10E", "JE", "QE", "KE", "AE")
    rodada = avaliador.determinar_vencedores(
        maos_jogadores={
            10: mao("2C", "3O"),
            11: mao("4C", "5O"),
        },
        cartas_comunitarias=comunitarias,
    )

    assert rodada.empate is True
    assert set(rodada.vencedores) == {10, 11}
    assert rodada.jogada_vencedora == "Royal Flush"


def test_validacoes_de_entrada_do_avaliador():
    avaliador = AvaliadorForcaMao()

    with pytest.raises(ValueError):
        avaliador.avaliar_melhor_mao(mao("AC", "KO", "QE", "JP"))

    with pytest.raises(ValueError):
        avaliador.avaliar_melhor_mao(mao("AC", "AC", "KO", "QE", "JP"))

    with pytest.raises(ValueError):
        AvaliadorForcaMao(estrategias=[])

    with pytest.raises(ValueError):
        avaliador.determinar_vencedores({10: mao("AC", "KO")}, mao("2E", "3P", "4C", "5O", "7E"))


def test_endpoint_vencedor_fluxo_completo_apos_iniciar(client):
    inicio = client.post("/poker/1/iniciar?idJogador=10")
    assert inicio.status_code == 200

    resposta = client.post("/poker/1/vencedor")
    dados = resposta.json()

    assert resposta.status_code == 200
    assert dados["sucesso"] is True
    assert dados["idPartida"] == 1
    assert dados["numeroMao"] == 1
    assert len(dados["cartasComunitarias"]) == 5
    assert len(dados["avaliacoes"]) == 3
    assert len(dados["vencedores"]) >= 1
    assert dados["pontosVencedor"] == dados["avaliacoes"][0]["pontos"]
    assert lobby_services.partidas[1].iniciada is False


def test_endpoint_vencedor_deterministico_e_notificacao_de_evento(client):
    eventos_recebidos: list[EventoPartidaEncerrada] = []
    registrar_ouvinte_partida_encerrada(eventos_recebidos.append)

    lobby_services.partidas[1].iniciada = True
    motor_services.distribuicoes[1] = DistribuicaoPartida(
        numero_mao=1,
        baralho=Baralho(),
        maos={
            10: criar_mao_jogador(10, "AC", "AO"),
            11: criar_mao_jogador(11, "KC", "KO"),
            12: criar_mao_jogador(12, "2C", "7O"),
        },
        cartas_comunitarias=mao("AE", "KP", "5C", "8O", "9E"),
    )

    resposta = client.post("/poker/1/vencedor")
    dados = resposta.json()

    assert resposta.status_code == 200
    assert dados["sucesso"] is True
    assert dados["empate"] is False
    assert dados["vencedores"] == [10]
    assert dados["jogadaVencedora"] == "Trinca"
    assert [a["idJogador"] for a in dados["avaliacoes"]] == [10, 11, 12]

    assert len(eventos_recebidos) == 1
    evento = eventos_recebidos[0]
    assert evento.id_partida == 1
    assert evento.vencedores == [10]
    assert evento.jogadores == [10, 11, 12]
    assert evento.jogada_vencedora == "Trinca"
    assert evento.pontos_vencedor == dados["pontosVencedor"]

    remover_ouvinte_partida_encerrada(eventos_recebidos.append)


def test_endpoint_vencedor_com_empate_na_mesa(client):
    lobby_services.partidas[2].iniciada = True
    motor_services.distribuicoes[2] = DistribuicaoPartida(
        numero_mao=1,
        baralho=Baralho(),
        maos={
            20: criar_mao_jogador(20, "2C", "3O"),
            21: criar_mao_jogador(21, "2E", "3P"),
        },
        cartas_comunitarias=mao("10C", "JC", "QC", "KC", "AC"),
    )

    resposta = client.post("/poker/2/vencedor")
    dados = resposta.json()

    assert resposta.status_code == 200
    assert dados["sucesso"] is True
    assert dados["empate"] is True
    assert set(dados["vencedores"]) == {20, 21}
    assert dados["jogadaVencedora"] == "Royal Flush"


def test_endpoint_vencedor_erros_e_nova_mao_subsequente(client):
    inexistente = client.post("/poker/999/vencedor")
    assert inexistente.status_code == 404
    assert inexistente.json()["sucesso"] is False

    nao_iniciada = client.post("/poker/2/vencedor")
    assert nao_iniciada.status_code == 409
    assert nao_iniciada.json()["mensagem"] == "A partida não está em andamento."

    sem_distribuicao = client.post("/poker/3/vencedor")
    assert sem_distribuicao.status_code == 409

    client.post("/poker/1/iniciar?idJogador=10")
    primeira = client.post("/poker/1/vencedor")
    assert primeira.status_code == 200
    assert primeira.json()["numeroMao"] == 1

    repetida = client.post("/poker/1/vencedor")
    assert repetida.status_code == 409

    nova_mao_resp = client.post("/poker/1/iniciar?idJogador=10")
    assert nova_mao_resp.status_code == 200
    assert nova_mao_resp.json()["numeroMao"] == 2
