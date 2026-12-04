from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from app.modules.motorpartida.cartas import Carta
from app.modules.motorpartida.estrategias import (
    ESTRATEGIAS_PADRAO,
    EstrategiaAvaliacaoMao,
    ResultadoMao,
)


@dataclass(frozen=True)
class AvaliacaoJogador:
    id_jogador: int
    cartas_jogador: tuple[Carta, ...]
    resultado: ResultadoMao


@dataclass(frozen=True)
class ResultadoRodada:
    vencedores: tuple[int, ...]
    empate: bool
    jogada_vencedora: str
    pontos_vencedor: int
    avaliacoes: tuple[AvaliacaoJogador, ...]


class AvaliadorForcaMao:
    def __init__(
        self,
        estrategia: EstrategiaAvaliacaoMao | None = None,
        estrategias: Sequence[EstrategiaAvaliacaoMao] = ESTRATEGIAS_PADRAO,
    ):
        if not estrategias:
            raise ValueError("É necessário informar ao menos uma estratégia de avaliação.")
        self._estrategias: tuple[EstrategiaAvaliacaoMao, ...] = tuple(
            sorted(estrategias, key=lambda e: int(e.categoria), reverse=True)
        )
        self._estrategia_ativa: EstrategiaAvaliacaoMao = estrategia or self._estrategias[0]

    @property
    def estrategia_ativa(self) -> EstrategiaAvaliacaoMao:
        return self._estrategia_ativa

    def definir_estrategia(self, estrategia: EstrategiaAvaliacaoMao) -> None:
        self._estrategia_ativa = estrategia

    def avaliar_com_estrategia(self, cartas: Sequence[Carta]) -> ResultadoMao | None:
        return self._estrategia_ativa.avaliar(cartas)

    def avaliar_melhor_mao(self, cartas: Sequence[Carta]) -> ResultadoMao:
        for estrategia in self._estrategias:
            resultado = estrategia.avaliar(cartas)
            if resultado is not None:
                return resultado
        raise ValueError("Nenhuma estratégia pôde avaliar as cartas informadas.")

    def determinar_vencedores(
        self,
        maos_jogadores: Mapping[int, Sequence[Carta]],
        cartas_comunitarias: Sequence[Carta] = (),
    ) -> ResultadoRodada:
        if len(maos_jogadores) < 2:
            raise ValueError("São necessários pelo menos 2 jogadores para determinar o vencedor.")

        avaliacoes: list[AvaliacaoJogador] = []
        for id_jogador, cartas_privadas in maos_jogadores.items():
            cartas_combinadas = tuple(cartas_privadas) + tuple(cartas_comunitarias)
            resultado = self.avaliar_melhor_mao(cartas_combinadas)
            avaliacoes.append(
                AvaliacaoJogador(
                    id_jogador=id_jogador,
                    cartas_jogador=tuple(cartas_privadas),
                    resultado=resultado,
                )
            )

        avaliacoes_ordenadas = tuple(
            sorted(avaliacoes, key=lambda a: (a.resultado.pontos, -a.id_jogador), reverse=True)
        )
        maior_pontuacao = avaliacoes_ordenadas[0].resultado.pontos
        jogada_vencedora = avaliacoes_ordenadas[0].resultado.nome_jogada
        vencedores = tuple(
            a.id_jogador for a in avaliacoes_ordenadas if a.resultado.pontos == maior_pontuacao
        )

        return ResultadoRodada(
            vencedores=vencedores,
            empate=len(vencedores) > 1,
            jogada_vencedora=jogada_vencedora,
            pontos_vencedor=maior_pontuacao,
            avaliacoes=avaliacoes_ordenadas,
        )
