from dataclasses import dataclass

from app.core.events import EventoPartidaEncerrada, ObservadorPartidaEncerrada

PERCENTUAL_COMPLETO = 100.0
CASAS_DECIMAIS_TAXA = 2


@dataclass
class EstatisticaJogador:
    id_jogador: int
    partidas_jogadas: int = 0
    vitorias: int = 0
    empates: int = 0
    pontos_acumulados: int = 0
    ultima_jogada_vencedora: str | None = None

    @property
    def taxa_vitoria(self) -> float:
        if self.partidas_jogadas == 0:
            return 0.0
        return round((self.vitorias / self.partidas_jogadas) * PERCENTUAL_COMPLETO, CASAS_DECIMAIS_TAXA)


class RankingObserver(ObservadorPartidaEncerrada):
    def __init__(self) -> None:
        self._estatisticas: dict[int, EstatisticaJogador] = {}

    def atualizar(self, evento: EventoPartidaEncerrada) -> None:
        participantes = list(dict.fromkeys((*evento.jogadores, *evento.vencedores)))
        vencedores = list(dict.fromkeys(evento.vencedores))
        houve_empate = len(vencedores) > 1

        for id_jogador in participantes:
            estatistica = self._obter_ou_criar(id_jogador)
            estatistica.partidas_jogadas += 1

        for id_vencedor in vencedores:
            estatistica = self._obter_ou_criar(id_vencedor)
            estatistica.vitorias += 1
            if houve_empate:
                estatistica.empates += 1
            estatistica.pontos_acumulados += evento.pontos_vencedor
            estatistica.ultima_jogada_vencedora = evento.jogada_vencedora

    def obter_estatisticas_ordenadas(self) -> list[EstatisticaJogador]:
        return sorted(
            self._estatisticas.values(),
            key=lambda e: (-e.vitorias, -e.pontos_acumulados, -e.taxa_vitoria, e.id_jogador),
        )

    def obter_estatistica_jogador(self, id_jogador: int) -> EstatisticaJogador | None:
        return self._estatisticas.get(id_jogador)

    def limpar(self) -> None:
        self._estatisticas.clear()

    def _obter_ou_criar(self, id_jogador: int) -> EstatisticaJogador:
        if id_jogador not in self._estatisticas:
            self._estatisticas[id_jogador] = EstatisticaJogador(id_jogador=id_jogador)
        return self._estatisticas[id_jogador]
