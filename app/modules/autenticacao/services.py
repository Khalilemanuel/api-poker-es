from fastapi import status

from app.core.exceptions import PokerDomainError
from app.modules.autenticacao.schemas import LoginResponse, LogoutResponse
from app.modules.autenticacao.sessao import GerenciadorSessao
from app.modules.usuarios.schemas import Jogador
from app.modules.usuarios.services import gerar_hash_senha, jogadores


class AutenticacaoError(PokerDomainError):
    pass


def buscar_por_email(email: str) -> Jogador | None:
    email_normalizado = email.strip().lower()
    for jogador in jogadores.values():
        if jogador.email.lower() == email_normalizado:
            return jogador
    return None


def fazer_login(email: str, senha: str) -> LoginResponse:
    jogador = buscar_por_email(email)

    if jogador is None or jogador.senha_hash is None or jogador.senha_hash != gerar_hash_senha(senha):
        raise AutenticacaoError("E-mail ou senha incorretos.", status.HTTP_401_UNAUTHORIZED)

    if not jogador.ativo:
        raise AutenticacaoError("Esta conta está desativada.", status.HTTP_403_FORBIDDEN)

    token = GerenciadorSessao.obter_instancia().abrir_sessao(jogador.id)
    return LoginResponse(
        sucesso=True,
        mensagem=f"Bem-vindo, {jogador.nome}.",
        idJogador=jogador.id,
        token=token,
    )


def fazer_logout(token: str) -> LogoutResponse:
    gerenciador = GerenciadorSessao.obter_instancia()
    id_jogador = gerenciador.jogador_da_sessao(token)

    if id_jogador is None:
        raise AutenticacaoError("Sessão não encontrada ou já encerrada.", status.HTTP_401_UNAUTHORIZED)

    gerenciador.encerrar_sessao(token)
    return LogoutResponse(sucesso=True, mensagem=f"Sessão do jogador {id_jogador} encerrada.")
