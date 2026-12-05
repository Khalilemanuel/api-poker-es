from dataclasses import dataclass, field

from fastapi import status

from app.core.events import EventoPartidaEncerrada, publicar_partida_encerrada
from app.core.exceptions import PokerDomainError
from app.modules.lobby.services import partidas
from app.modules.motorpartida.avaliador import AvaliadorForcaMao
from app.modules.motorpartida.baralho import Baralho
from app.modules.motorpartida.cartas import Carta
from app.modules.motorpartida.distribuicao import CARTAS_POR_JOGADOR, MaoJogador, distribuir_cartas
from app.modules.motorpartida.schemas import (
    AvaliacaoJogadorResponse,
    InicioPartidaResponse,
    VencedorPartidaResponse,
)

MIN_JOGADORES = 2
CARTAS_COMUNITARIAS = 5


class InicioPartidaError(PokerDomainError):
    pass


class ApuracaoVencedorError(PokerDomainError):
    pass


@dataclass
class DistribuicaoPartida:
    numero_mao: int
    baralho: Baralho
    maos: dict[int, MaoJogador]
    cartas_comunitarias: list[Carta] = field(default_factory=list)


distribuicoes: dict[int, DistribuicaoPartida] = {}


def nova_mao(id_partida: int, jogadores: list[int], baralho: Baralho | None = None) -> DistribuicaoPartida:
    baralho = baralho or Baralho()
    baralho.embaralhar()
    anterior = distribuicoes.get(id_partida)
    distribuicao = DistribuicaoPartida(
        numero_mao=anterior.numero_mao + 1 if anterior else 1,
        baralho=baralho,
        maos=distribuir_cartas(jogadores, baralho),
    )
    distribuicoes[id_partida] = distribuicao
    return distribuicao


def iniciar_partida(id_partida: int, id_jogador: int) -> InicioPartidaResponse:
    partida = partidas.get(id_partida)

    if partida is None:
        raise InicioPartidaError("Partida não encontrada.", status.HTTP_404_NOT_FOUND)

    if partida.id_criador != id_jogador:
        raise InicioPartidaError(
            "Apenas o jogador que criou a mesa pode iniciar a partida.", status.HTTP_403_FORBIDDEN
        )

    if partida.iniciada:
        raise InicioPartidaError("A partida já foi iniciada.", status.HTTP_409_CONFLICT)

    if len(partida.jogadores) < MIN_JOGADORES:
        raise InicioPartidaError(
            f"São necessários pelo menos {MIN_JOGADORES} jogadores para iniciar a partida.",
            status.HTTP_409_CONFLICT,
        )

    distribuicao = nova_mao(id_partida, list(partida.jogadores))
    partida.iniciada = True

    mao = distribuicao.maos.get(id_jogador)
    return InicioPartidaResponse(
        sucesso=True,
        mensagem=f"Partida {id_partida} iniciada. As cartas foram distribuídas.",
        idPartida=id_partida,
        idJogador=id_jogador,
        numeroMao=distribuicao.numero_mao,
        jogadores=list(distribuicao.maos),
        cartasPorJogador=CARTAS_POR_JOGADOR,
        suasCartas=mao.visualizar_cartas() if mao else [],
    )


def apurar_vencedor_partida(
    id_partida: int,
    avaliador: AvaliadorForcaMao | None = None,
) -> VencedorPartidaResponse:
    partida = partidas.get(id_partida)

    if partida is None:
        raise ApuracaoVencedorError("Partida não encontrada.", status.HTTP_404_NOT_FOUND)

    if not partida.iniciada:
        raise ApuracaoVencedorError("A partida não está em andamento.", status.HTTP_409_CONFLICT)

    distribuicao = distribuicoes.get(id_partida)
    if distribuicao is None or len(distribuicao.maos) < MIN_JOGADORES:
        raise ApuracaoVencedorError(
            "As cartas desta partida ainda não foram distribuídas.",
            status.HTTP_409_CONFLICT,
        )

    while len(distribuicao.cartas_comunitarias) < CARTAS_COMUNITARIAS:
        distribuicao.cartas_comunitarias.append(distribuicao.baralho.comprar())

    avaliador_mao = avaliador or AvaliadorForcaMao()
    maos_jogadores = {
        id_jogador: mao.visualizar_cartas() for id_jogador, mao in distribuicao.maos.items()
    }
    resultado = avaliador_mao.determinar_vencedores(
        maos_jogadores=maos_jogadores,
        cartas_comunitarias=distribuicao.cartas_comunitarias,
    )

    partida.iniciada = False

    publicar_partida_encerrada(
        EventoPartidaEncerrada(
            id_partida=id_partida,
            numero_mao=distribuicao.numero_mao,
            vencedores=list(resultado.vencedores),
            jogadores=list(maos_jogadores.keys()),
            jogada_vencedora=resultado.jogada_vencedora,
            pontos_vencedor=resultado.pontos_vencedor,
        )
    )

    avaliacoes_response = [
        AvaliacaoJogadorResponse(
            idJogador=item.id_jogador,
            cartasJogador=list(item.cartas_jogador),
            melhorMao=list(item.resultado.melhores_cartas),
            jogada=item.resultado.nome_jogada,
            categoria=int(item.resultado.categoria),
            pontos=item.resultado.pontos,
        )
        for item in resultado.avaliacoes
    ]

    if resultado.empate:
        ids_formatados = ", ".join(str(v) for v in resultado.vencedores)
        mensagem = (
            f"Empate na partida {id_partida} entre os jogadores {ids_formatados} "
            f"com {resultado.jogada_vencedora} ({resultado.pontos_vencedor} pontos)."
        )
    else:
        mensagem = (
            f"Jogador {resultado.vencedores[0]} venceu a partida {id_partida} "
            f"com {resultado.jogada_vencedora} ({resultado.pontos_vencedor} pontos)."
        )

    return VencedorPartidaResponse(
        sucesso=True,
        mensagem=mensagem,
        idPartida=id_partida,
        numeroMao=distribuicao.numero_mao,
        empate=resultado.empate,
        vencedores=list(resultado.vencedores),
        jogadaVencedora=resultado.jogada_vencedora,
        pontosVencedor=resultado.pontos_vencedor,
        cartasComunitarias=list(distribuicao.cartas_comunitarias),
        avaliacoes=avaliacoes_response,
    )
