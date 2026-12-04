"""Estratégias de avaliação de mãos de Pôquer (US27, US28 e US29) — Padrão Strategy (GoF).

Justificativa do Padrão Strategy:
No Texas Hold'em existem 10 combinações distintas de jogadas (de Carta Alta até Royal Flush),
cada uma com sua própria regra de formação e critério de desempate (kickers). O uso do padrão
comportamental Strategy encapsula cada combinação em uma classe independente e intercambiável
que implementa a interface comum `EstrategiaAvaliacaoMao`. Isso elimina estruturas condicionais
extensas e acopladas, permite testar unitariamente cada possibilidade de jogo de forma isolada
e atende ao Princípio Aberto/Fechado (OCP) e ao Princípio da Responsabilidade Única (SRP).
"""

from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from enum import IntEnum
from itertools import combinations

from app.modules.motorpartida.cartas import Carta, ValorCarta

TAMANHO_MAO_AVALIADA = 5
MAXIMO_CARTAS_AVALIACAO = 7
BASE_DESEMPATE = 15
MULTIPLICADOR_CATEGORIA = 1_000_000
SEQUENCIA_BAIXA_AS = (14, 5, 4, 3, 2)

PESO_VALOR: dict[ValorCarta, int] = {
    ValorCarta.DOIS: 2,
    ValorCarta.TRES: 3,
    ValorCarta.QUATRO: 4,
    ValorCarta.CINCO: 5,
    ValorCarta.SEIS: 6,
    ValorCarta.SETE: 7,
    ValorCarta.OITO: 8,
    ValorCarta.NOVE: 9,
    ValorCarta.DEZ: 10,
    ValorCarta.VALETE: 11,
    ValorCarta.DAMA: 12,
    ValorCarta.REI: 13,
    ValorCarta.AS: 14,
}


class CategoriaMao(IntEnum):
    CARTA_ALTA = 1
    UM_PAR = 2
    DOIS_PARES = 3
    TRINCA = 4
    SEQUENCIA = 5
    FLUSH = 6
    FULL_HOUSE = 7
    QUADRA = 8
    STRAIGHT_FLUSH = 9
    ROYAL_FLUSH = 10


def calcular_pontos(categoria: CategoriaMao, desempate: tuple[int, ...]) -> int:
    pesos_ajustados = (desempate + (0,) * TAMANHO_MAO_AVALIADA)[:TAMANHO_MAO_AVALIADA]
    valor_desempate = 0
    for peso in pesos_ajustados:
        valor_desempate = valor_desempate * BASE_DESEMPATE + peso
    return int(categoria) * MULTIPLICADOR_CATEGORIA + valor_desempate


@dataclass(frozen=True)
class AnaliseCincoCartas:
    cartas_ordenadas: tuple[Carta, ...]
    valores_decrescentes: tuple[int, ...]
    contagens: tuple[int, ...]
    valores_por_grupo: tuple[int, ...]
    eh_mesmo_naipe: bool
    maior_carta_sequencia: int | None

    @classmethod
    def a_partir_de(cls, cartas: tuple[Carta, ...]) -> "AnaliseCincoCartas":
        frequencias = Counter(PESO_VALOR[carta.valor] for carta in cartas)
        grupos = sorted(frequencias.items(), key=lambda item: (item[1], item[0]), reverse=True)
        contagens = tuple(qtd for _, qtd in grupos)
        valores_por_grupo = tuple(valor for valor, _ in grupos)
        valores_decrescentes = tuple(sorted((PESO_VALOR[c.valor] for c in cartas), reverse=True))
        eh_mesmo_naipe = len({c.naipe for c in cartas}) == 1
        maior_sequencia = cls._identificar_sequencia(valores_decrescentes)
        cartas_ordenadas = cls._ordenar_cartas(cartas, frequencias, valores_decrescentes)

        return cls(
            cartas_ordenadas=cartas_ordenadas,
            valores_decrescentes=valores_decrescentes,
            contagens=contagens,
            valores_por_grupo=valores_por_grupo,
            eh_mesmo_naipe=eh_mesmo_naipe,
            maior_carta_sequencia=maior_sequencia,
        )

    @staticmethod
    def _identificar_sequencia(valores_decrescentes: tuple[int, ...]) -> int | None:
        if len(set(valores_decrescentes)) != TAMANHO_MAO_AVALIADA:
            return None
        if valores_decrescentes[0] - valores_decrescentes[-1] == TAMANHO_MAO_AVALIADA - 1:
            return valores_decrescentes[0]
        if valores_decrescentes == SEQUENCIA_BAIXA_AS:
            return 5
        return None

    @staticmethod
    def _ordenar_cartas(
        cartas: tuple[Carta, ...],
        frequencias: Counter[int],
        valores_decrescentes: tuple[int, ...],
    ) -> tuple[Carta, ...]:
        if valores_decrescentes == SEQUENCIA_BAIXA_AS:
            return tuple(
                sorted(
                    cartas,
                    key=lambda c: (1 if c.valor == ValorCarta.AS else PESO_VALOR[c.valor], c.naipe.value),
                    reverse=True,
                )
            )
        return tuple(
            sorted(
                cartas,
                key=lambda c: (frequencias[PESO_VALOR[c.valor]], PESO_VALOR[c.valor], c.naipe.value),
                reverse=True,
            )
        )


@dataclass(frozen=True)
class ResultadoMao:
    categoria: CategoriaMao
    nome_jogada: str
    pontos: int
    desempate: tuple[int, ...]
    melhores_cartas: tuple[Carta, ...]


class EstrategiaAvaliacaoMao(ABC):
    categoria: CategoriaMao
    nome: str

    def avaliar(self, cartas: Sequence[Carta]) -> ResultadoMao | None:
        self._validar_entrada(cartas)
        melhor_desempate: tuple[int, ...] | None = None
        melhores_cartas: tuple[Carta, ...] | None = None

        for subconjunto in combinations(cartas, TAMANHO_MAO_AVALIADA):
            analise = AnaliseCincoCartas.a_partir_de(subconjunto)
            desempate = self._avaliar_cinco_cartas(analise)
            if desempate is not None and (melhor_desempate is None or desempate > melhor_desempate):
                melhor_desempate = desempate
                melhores_cartas = analise.cartas_ordenadas

        if melhor_desempate is None or melhores_cartas is None:
            return None

        return ResultadoMao(
            categoria=self.categoria,
            nome_jogada=self.nome,
            pontos=calcular_pontos(self.categoria, melhor_desempate),
            desempate=melhor_desempate,
            melhores_cartas=melhores_cartas,
        )

    @staticmethod
    def _validar_entrada(cartas: Sequence[Carta]) -> None:
        if len(cartas) < TAMANHO_MAO_AVALIADA or len(cartas) > MAXIMO_CARTAS_AVALIACAO:
            raise ValueError(
                f"São necessárias entre {TAMANHO_MAO_AVALIADA} e {MAXIMO_CARTAS_AVALIACAO} cartas para avaliação."
            )
        if len(set(cartas)) != len(cartas):
            raise ValueError("Não são permitidas cartas duplicadas na avaliação.")

    @abstractmethod
    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        """Retorna a tupla de pesos de desempate caso as 5 cartas formem a combinação, ou None."""


class RoyalFlushStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.ROYAL_FLUSH
    nome = "Royal Flush"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if analise.eh_mesmo_naipe and analise.maior_carta_sequencia == PESO_VALOR[ValorCarta.AS]:
            return (PESO_VALOR[ValorCarta.AS],)
        return None


class StraightFlushStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.STRAIGHT_FLUSH
    nome = "Straight Flush"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if (
            analise.eh_mesmo_naipe
            and analise.maior_carta_sequencia is not None
            and analise.maior_carta_sequencia < PESO_VALOR[ValorCarta.AS]
        ):
            return (analise.maior_carta_sequencia,)
        return None


class QuadraStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.QUADRA
    nome = "Quadra"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if analise.contagens == (4, 1):
            return analise.valores_por_grupo
        return None


class FullHouseStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.FULL_HOUSE
    nome = "Full House"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if analise.contagens == (3, 2):
            return analise.valores_por_grupo
        return None


class FlushStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.FLUSH
    nome = "Flush"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if analise.eh_mesmo_naipe and analise.maior_carta_sequencia is None:
            return analise.valores_decrescentes
        return None


class SequenciaStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.SEQUENCIA
    nome = "Sequência"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if not analise.eh_mesmo_naipe and analise.maior_carta_sequencia is not None:
            return (analise.maior_carta_sequencia,)
        return None


class TrincaStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.TRINCA
    nome = "Trinca"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if analise.contagens == (3, 1, 1):
            return analise.valores_por_grupo
        return None


class DoisParesStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.DOIS_PARES
    nome = "Dois Pares"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if analise.contagens == (2, 2, 1):
            return analise.valores_por_grupo
        return None


class ParStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.UM_PAR
    nome = "Um Par"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if analise.contagens == (2, 1, 1, 1):
            return analise.valores_por_grupo
        return None


class CartaAltaStrategy(EstrategiaAvaliacaoMao):
    categoria = CategoriaMao.CARTA_ALTA
    nome = "Carta Alta"

    def _avaliar_cinco_cartas(self, analise: AnaliseCincoCartas) -> tuple[int, ...] | None:
        if (
            analise.contagens == (1, 1, 1, 1, 1)
            and not analise.eh_mesmo_naipe
            and analise.maior_carta_sequencia is None
        ):
            return analise.valores_decrescentes
        return None


ESTRATEGIAS_PADRAO: tuple[EstrategiaAvaliacaoMao, ...] = (
    RoyalFlushStrategy(),
    StraightFlushStrategy(),
    QuadraStrategy(),
    FullHouseStrategy(),
    FlushStrategy(),
    SequenciaStrategy(),
    TrincaStrategy(),
    DoisParesStrategy(),
    ParStrategy(),
    CartaAltaStrategy(),
)
