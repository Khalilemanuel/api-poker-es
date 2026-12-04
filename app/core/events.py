from abc import ABC, abstractmethod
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


class ObservadorPartidaEncerrada(ABC):
    @abstractmethod
    def atualizar(self, evento: EventoPartidaEncerrada) -> None:
        raise NotImplementedError

    def __call__(self, evento: EventoPartidaEncerrada) -> None:
        self.atualizar(evento)


OuvintePartidaEncerrada = ObservadorPartidaEncerrada | Callable[[EventoPartidaEncerrada], None]


class PublicadorPartidaEncerrada:
    def __init__(self) -> None:
        self._ouvintes: list[OuvintePartidaEncerrada] = []

    @property
    def ouvintes(self) -> tuple[OuvintePartidaEncerrada, ...]:
        return tuple(self._ouvintes)

    def registrar(self, ouvinte: OuvintePartidaEncerrada) -> None:
        if ouvinte not in self._ouvintes:
            self._ouvintes.append(ouvinte)

    def remover(self, ouvinte: OuvintePartidaEncerrada) -> None:
        if ouvinte in self._ouvintes:
            self._ouvintes.remove(ouvinte)

    def limpar(self) -> None:
        self._ouvintes.clear()

    def notificar(self, evento: EventoPartidaEncerrada) -> None:
        for ouvinte in list(self._ouvintes):
            ouvinte(evento)


publicador_partida_encerrada = PublicadorPartidaEncerrada()


def registrar_ouvinte_partida_encerrada(ouvinte: OuvintePartidaEncerrada) -> None:
    publicador_partida_encerrada.registrar(ouvinte)


def remover_ouvinte_partida_encerrada(ouvinte: OuvintePartidaEncerrada) -> None:
    publicador_partida_encerrada.remover(ouvinte)


def limpar_ouvintes_partida_encerrada() -> None:
    publicador_partida_encerrada.limpar()


def publicar_partida_encerrada(evento: EventoPartidaEncerrada) -> None:
    publicador_partida_encerrada.notificar(evento)
