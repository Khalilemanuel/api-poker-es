from fastapi import status

from app.core.exceptions import PokerDomainError
from app.modules.lobby.schemas import (
    EntradaPartidaResponse,
    Partida,
    PartidaAbertaResponse,
    SaidaPartidaResponse,
)
from app.modules.usuarios.services import jogadores


class EntradaPartidaError(PokerDomainError):
    pass


class SaidaPartidaError(PokerDomainError):
    pass


def criar_partidas_exemplo() -> dict[int, Partida]:
    return {
        1: Partida(id=1),
        2: Partida(id=2, jogadores=[10, 11], max_jogadores=2, id_criador=10),
        3: Partida(id=3, jogadores=[20, 21], id_criador=20),
    }


partidas: dict[int, Partida] = criar_partidas_exemplo()


def entrar_partida(id_partida: int, id_jogador: int) -> EntradaPartidaResponse:
    partida = partidas.get(id_partida)

    if partida is None:
        raise EntradaPartidaError("Partida não encontrada.", status.HTTP_404_NOT_FOUND)

    jogador = jogadores.get(id_jogador)
    if jogador is None:
        raise EntradaPartidaError("Jogador não encontrado.", status.HTTP_404_NOT_FOUND)

    if not jogador.ativo:
        raise EntradaPartidaError("Esta conta está desativada.", status.HTTP_403_FORBIDDEN)

    if id_jogador in partida.jogadores:
        raise EntradaPartidaError("O jogador já está nesta partida.", status.HTTP_409_CONFLICT)

    if partida.iniciada:
        raise EntradaPartidaError("A partida já foi iniciada.", status.HTTP_409_CONFLICT)

    if len(partida.jogadores) >= partida.max_jogadores:
        raise EntradaPartidaError("A mesa está cheia.", status.HTTP_409_CONFLICT)

    partida.jogadores.append(id_jogador)
    if partida.id_criador is None:
        partida.id_criador = partida.jogadores[0]

    return EntradaPartidaResponse(
        sucesso=True,
        mensagem=f"Jogador {id_jogador} entrou na partida {id_partida}.",
        idPartida=id_partida,
        idJogador=id_jogador,
    )


def sair_partida(id_partida: int, id_jogador: int) -> SaidaPartidaResponse:
    partida = partidas.get(id_partida)

    if partida is None:
        raise SaidaPartidaError("Partida não encontrada.", status.HTTP_404_NOT_FOUND)

    if id_jogador not in partida.jogadores:
        raise SaidaPartidaError("O jogador não está nesta partida.", status.HTTP_409_CONFLICT)

    if partida.iniciada:
        raise SaidaPartidaError("A partida já foi iniciada.", status.HTTP_409_CONFLICT)

    partida.jogadores.remove(id_jogador)
    if partida.id_criador == id_jogador:
        partida.id_criador = partida.jogadores[0] if partida.jogadores else None

    return SaidaPartidaResponse(
        sucesso=True,
        mensagem=f"Jogador {id_jogador} saiu da partida {id_partida}.",
        idPartida=id_partida,
        idJogador=id_jogador,
    )


def listar_partidas_abertas(apenas_com_vagas: bool = False) -> list[PartidaAbertaResponse]:
    partidas_ordenadas = sorted(partidas.values(), key=lambda p: p.id)
    lista_abertas = []
    for partida in partidas_ordenadas:
        if partida.iniciada:
            continue
        if apenas_com_vagas and len(partida.jogadores) >= partida.max_jogadores:
            continue
        lista_abertas.append(PartidaAbertaResponse.from_partida(partida))
    return lista_abertas
