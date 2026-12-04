from fastapi import APIRouter, Query, status

from app.modules.estatisticas.schemas import ItemRankingResponse
from app.modules.estatisticas.services import listar_ranking

router = APIRouter(tags=["Estatísticas e Ranking"])


@router.get(
    "/ranking",
    response_model=list[ItemRankingResponse],
    status_code=status.HTTP_200_OK,
    summary="Consulta do ranking geral dos jogadores (US38)",
    description=(
        "Retorna o ranking geral dos jogadores ordenado por desempenho, atualizado "
        "automaticamente a cada partida encerrada por meio do padrão **Observer**.\n\n"
        "**Critérios de ordenação:**\n"
        "1. Maior número de vitórias\n"
        "2. Maior pontuação acumulada em jogadas vencedoras\n"
        "3. Maior taxa de vitória (%)\n"
        "4. Menor `idJogador` (desempate determinístico)"
    ),
    responses={
        200: {
            "description": "Ranking de jogadores retornado com sucesso.",
            "model": list[ItemRankingResponse],
        },
    },
)
def consultar_ranking(
    limite: int | None = Query(
        None,
        ge=1,
        description="Quantidade máxima de jogadores a retornar no topo do ranking.",
        examples=[10],
    ),
):
    return listar_ranking(limite=limite)
