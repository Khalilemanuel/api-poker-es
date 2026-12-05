from fastapi import APIRouter, Path, Query, status
from fastapi.responses import JSONResponse

from app.core.exceptions import PokerDomainError
from app.core.facade import facade
from app.modules.lobby.schemas import (
    EntradaPartidaResponse,
    PartidaAbertaResponse,
    SaidaPartidaResponse,
)

router = APIRouter(tags=["Lobby e Mesas"])


@router.get(
    "/partidasAbertas",
    response_model=list[PartidaAbertaResponse],
    status_code=status.HTTP_200_OK,
    summary="Consulta de partidas abertas / disponíveis (US09)",
    description=(
        "Retorna a lista de partidas disponíveis para entrada: as que ainda não foram iniciadas e têm vaga.\n\n"
        "Cada item da lista contém:\n"
        "- `id`: Identificador único da partida\n"
        "- `participantesAtuais`: Quantidade de participantes atualmente na mesa\n"
        "- `numeroMaximoPermitidos`: Número máximo permitido de jogadores na mesa\n"
        "- `jogadores`: Lista com os identificadores dos jogadores na mesa\n\n"
        "Com `apenasComVagas=false`, a lista também traz as mesas cheias que ainda não foram iniciadas."
    ),
    responses={
        200: {
            "description": "Lista de partidas abertas retornada com sucesso.",
            "model": list[PartidaAbertaResponse],
        },
    },
)
def consultar_partidas_abertas(
    apenasComVagas: bool = Query(
        True,
        description="Se false, inclui também as mesas cheias que ainda não foram iniciadas.",
        examples=[True],
    ),
):
    return facade.listar_partidas_abertas(apenas_com_vagas=apenasComVagas)



@router.post(
    "/{idPartida}/entrar",
    response_model=EntradaPartidaResponse,
    status_code=status.HTTP_200_OK,
    summary="Entrada de jogador em uma partida (US10)",
    description=(
        "Permite que um jogador entre em uma mesa de pôquer disponível.\n\n"
        "**Regras e Validações:**\n"
        "- A partida e o jogador devem existir (retorna 404 se inexistentes).\n"
        "- A conta do jogador deve estar ativa (retorna 403 se desativada).\n"
        "- A partida não pode ter sido iniciada (retorna 409 se em andamento).\n"
        "- A mesa não pode estar cheia (retorna 409 se lotação atingida).\n"
        "- O jogador não pode já estar presente na mesa (retorna 409 se duplicado)."
    ),
    responses={
        200: {
            "description": "Jogador entrou na partida com sucesso.",
            "model": EntradaPartidaResponse,
        },
        403: {
            "description": "Conta do jogador está desativada.",
            "model": EntradaPartidaResponse,
        },
        404: {
            "description": "Partida ou jogador não encontrado.",
            "model": EntradaPartidaResponse,
        },
        409: {
            "description": "Conflito: mesa cheia, partida iniciada ou jogador duplicado.",
            "model": EntradaPartidaResponse,
        },
    },
)
def entrar_na_partida(
    idPartida: int = Path(..., description="Identificador único da partida desejada.", examples=[1]),
    idJogador: int = Query(..., description="Identificador único do jogador que deseja entrar.", examples=[20]),
):
    try:
        return facade.entrar_partida(id_partida=idPartida, id_jogador=idJogador)
    except PokerDomainError as erro:
        return JSONResponse(
            status_code=erro.status_code,
            content=EntradaPartidaResponse(
                sucesso=False,
                mensagem=erro.mensagem,
                idPartida=idPartida,
                idJogador=idJogador,
            ).model_dump(),
        )


@router.post(
    "/{idPartida}/sair",
    response_model=SaidaPartidaResponse,
    status_code=status.HTTP_200_OK,
    summary="Saída de jogador de uma partida (US11)",
    description=(
        "Permite que um jogador saia de uma mesa de pôquer antes do início da partida.\n\n"
        "**Regras e Validações:**\n"
        "- A partida deve existir (retorna 404 se inexistente).\n"
        "- O jogador deve estar presente na mesa (retorna 409 caso contrário).\n"
        "- A partida não pode ter sido iniciada (retorna 409 se em andamento)."
    ),
    responses={
        200: {
            "description": "Jogador saiu da partida com sucesso.",
            "model": SaidaPartidaResponse,
        },
        404: {
            "description": "Partida não encontrada.",
            "model": SaidaPartidaResponse,
        },
        409: {
            "description": "Conflito: jogador fora da mesa ou partida já iniciada.",
            "model": SaidaPartidaResponse,
        },
    },
)
def sair_da_partida(
    idPartida: int = Path(..., description="Identificador único da partida.", examples=[1]),
    idJogador: int = Query(..., description="Identificador único do jogador que deseja sair.", examples=[20]),
):
    try:
        return facade.sair_partida(id_partida=idPartida, id_jogador=idJogador)
    except PokerDomainError as erro:
        return JSONResponse(
            status_code=erro.status_code,
            content=SaidaPartidaResponse(
                sucesso=False,
                mensagem=erro.mensagem,
                idPartida=idPartida,
                idJogador=idJogador,
            ).model_dump(),
        )
