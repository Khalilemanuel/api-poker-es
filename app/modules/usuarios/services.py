import hashlib

from fastapi import status

from app.core.exceptions import PokerDomainError
from app.modules.usuarios.schemas import CadastroJogadorRequest, CadastroJogadorResponse, Jogador


class CadastroJogadorError(PokerDomainError):
    pass


jogadores: dict[int, Jogador] = {
    10: Jogador(id=10, nome="Carlos Silva", email="carlos@poker.com", username="carlos_poker", avatar="avatar1.png", saldo=1500.0),
    20: Jogador(id=20, nome="Ana Souza", email="ana@poker.com", username="ana_poker", avatar="avatar2.png", saldo=2000.0),
}

_proximo_id: int = 100
SALDO_INICIAL = 1000.0


def gerar_hash_senha(senha: str) -> str:
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


def cadastrar_jogador(dados: CadastroJogadorRequest) -> CadastroJogadorResponse:
    global _proximo_id

    email_normalizado = dados.email.strip().lower()
    if any(j.email.lower() == email_normalizado for j in jogadores.values()):
        raise CadastroJogadorError(
            "Já existe um jogador cadastrado com este e-mail.",
            status.HTTP_409_CONFLICT,
        )

    username_normalizado = dados.username.strip().lower()
    if any(j.username.lower() == username_normalizado for j in jogadores.values()):
        raise CadastroJogadorError(
            "Já existe um jogador cadastrado com este nome de usuário.",
            status.HTTP_409_CONFLICT,
        )

    novo_id = _proximo_id
    _proximo_id += 1

    novo_jogador = Jogador(
        id=novo_id,
        nome=dados.nome.strip(),
        email=email_normalizado,
        username=dados.username.strip(),
        avatar=dados.avatar or "avatar_padrao.png",
        saldo=SALDO_INICIAL,
        ativo=True,
        senha_hash=gerar_hash_senha(dados.senha),
    )

    jogadores[novo_id] = novo_jogador

    return CadastroJogadorResponse(
        sucesso=True,
        mensagem=f"Jogador '{novo_jogador.nome}' cadastrado com sucesso.",
        idJogador=novo_jogador.id,
        nome=novo_jogador.nome,
        email=novo_jogador.email,
        username=novo_jogador.username,
        avatar=novo_jogador.avatar,
        saldo=novo_jogador.saldo,
    )
