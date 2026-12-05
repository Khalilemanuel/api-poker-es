from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.core.exceptions import PokerDomainError
from app.core.facade import facade
from app.modules.autenticacao.schemas import Credenciais, LoginResponse, LogoutRequest, LogoutResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Login do jogador (US02)",
    description=(
        "Permite que um jogador cadastrado entre no sistema com e-mail e senha. Em caso de sucesso, "
        "uma sessão é aberta e o token dela é devolvido para ser usado nas próximas requisições.\n\n"
        "**Regras e Validações:**\n"
        "- O e-mail não diferencia maiúsculas de minúsculas.\n"
        "- E-mail inexistente ou senha incorreta retornam 401, com a mesma mensagem nos dois casos.\n"
        "- Conta desativada retorna 403.\n"
        "- As sessões ficam no GerenciadorSessao, instância única da aplicação (padrão Singleton)."
    ),
    responses={
        200: {"description": "Login realizado e sessão aberta.", "model": LoginResponse},
        401: {"description": "E-mail ou senha incorretos.", "model": LoginResponse},
        403: {"description": "Conta desativada.", "model": LoginResponse},
    },
)
def login(dados: Credenciais):
    try:
        jogador, token = facade.fazer_login(dados.email, dados.senha)
    except PokerDomainError as erro:
        return JSONResponse(
            status_code=erro.status_code,
            content=LoginResponse(sucesso=False, mensagem=erro.mensagem).model_dump(),
        )

    return LoginResponse(
        sucesso=True,
        mensagem=f"Bem-vindo, {jogador.nome}.",
        idJogador=jogador.id,
        token=token,
    )


@router.post(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout do jogador (US03)",
    description=(
        "Encerra a sessão do jogador, impedindo que outras pessoas usem a conta com o mesmo token.\n\n"
        "**Regras e Validações:**\n"
        "- Token inexistente ou de sessão já encerrada retorna 401.\n"
        "- Depois do logout, o token deixa de valer."
    ),
    responses={
        200: {"description": "Sessão encerrada.", "model": LogoutResponse},
        401: {"description": "Sessão não encontrada ou já encerrada.", "model": LogoutResponse},
    },
)
def logout(dados: LogoutRequest):
    try:
        id_jogador = facade.fazer_logout(dados.token)
    except PokerDomainError as erro:
        return JSONResponse(
            status_code=erro.status_code,
            content=LogoutResponse(sucesso=False, mensagem=erro.mensagem).model_dump(),
        )

    return LogoutResponse(sucesso=True, mensagem=f"Sessão do jogador {id_jogador} encerrada.")
