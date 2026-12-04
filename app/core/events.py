from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class EventoPartidaEncerrada:
    id_partida: int
    numero_mao: int
    vencedores: list[int]
    jogadores: list[int]
    jogada_vencedora: str
    pontos_vencedor: int
    fichas: float = 0.0


OuvintePartidaEncerrada = Callable[[EventoPartidaEncerrada], None]

_ouvintes_partida_encerrada: list[OuvintePartidaEncerrada] = []


def registrar_ouvinte_partida_encerrada(ouvinte: OuvintePartidaEncerrada) -> None:
    if ouvinte not in _ouvintes_partida_encerrada:
        _ouvintes_partida_encerrada.append(ouvinte)


def remover_ouvinte_partida_encerrada(ouvinte: OuvintePartidaEncerrada) -> None:
    if ouvinte in _ouvintes_partida_encerrada:
        _ouvintes_partida_encerrada.remove(ouvinte)


def limpar_ouvintes_partida_encerrada() -> None:
    _ouvintes_partida_encerrada.clear()


def publicar_partida_encerrada(evento: EventoPartidaEncerrada) -> None:
    for ouvinte in list(_ouvintes_partida_encerrada):
        ouvinte(evento)
