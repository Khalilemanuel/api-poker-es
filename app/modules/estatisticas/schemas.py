from pydantic import BaseModel, Field

from app.modules.estatisticas.observer import EstatisticaJogador


class ItemRankingResponse(BaseModel):
    posicao: int = Field(..., ge=1, description="Posição do jogador no ranking geral.")
    idJogador: int = Field(..., description="Identificador único do jogador.")
    nome: str = Field(..., description="Nome do jogador.")
    username: str | None = Field(default=None, description="Nome de usuário do jogador, quando cadastrado.")
    vitorias: int = Field(..., ge=0, description="Quantidade total de vitórias acumuladas.")
    empates: int = Field(..., ge=0, description="Quantidade de partidas encerradas em empate vencido pelo jogador.")
    partidasJogadas: int = Field(..., ge=0, description="Quantidade total de partidas encerradas disputadas.")
    taxaVitoria: float = Field(..., ge=0.0, le=100.0, description="Percentual de vitórias em relação às partidas jogadas.")
    pontosAcumulados: int = Field(..., ge=0, description="Soma dos pontos obtidos nas jogadas vencedoras.")
    ultimaJogadaVencedora: str | None = Field(
        default=None,
        description="Nome da última combinação vencedora obtida pelo jogador.",
    )

    @classmethod
    def a_partir_de(
        cls,
        posicao: int,
        estatistica: EstatisticaJogador,
        nome: str,
        username: str | None = None,
    ) -> "ItemRankingResponse":
        return cls(
            posicao=posicao,
            idJogador=estatistica.id_jogador,
            nome=nome,
            username=username,
            vitorias=estatistica.vitorias,
            empates=estatistica.empates,
            partidasJogadas=estatistica.partidas_jogadas,
            taxaVitoria=estatistica.taxa_vitoria,
            pontosAcumulados=estatistica.pontos_acumulados,
            ultimaJogadaVencedora=estatistica.ultima_jogada_vencedora,
        )
