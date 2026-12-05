from app.modules.autenticacao.schemas import LoginResponse, LogoutResponse
from app.modules.autenticacao.services import fazer_login, fazer_logout
from app.modules.estatisticas.schemas import ItemRankingResponse
from app.modules.estatisticas.services import listar_ranking
from app.modules.lobby.schemas import (
    EntradaPartidaResponse,
    PartidaAbertaResponse,
    SaidaPartidaResponse,
)
from app.modules.lobby.services import entrar_partida, listar_partidas_abertas, sair_partida
from app.modules.motorpartida.schemas import InicioPartidaResponse, VencedorPartidaResponse
from app.modules.motorpartida.services import apurar_vencedor_partida, iniciar_partida
from app.modules.usuarios.schemas import CadastroJogadorRequest, CadastroJogadorResponse
from app.modules.usuarios.services import cadastrar_jogador


class PokerFacade:
    def cadastrar_jogador(self, dados: CadastroJogadorRequest) -> CadastroJogadorResponse:
        return cadastrar_jogador(dados)

    def fazer_login(self, email: str, senha: str) -> LoginResponse:
        return fazer_login(email, senha)

    def fazer_logout(self, token: str) -> LogoutResponse:
        return fazer_logout(token)

    def listar_partidas_abertas(self, apenas_com_vagas: bool = False) -> list[PartidaAbertaResponse]:
        return listar_partidas_abertas(apenas_com_vagas=apenas_com_vagas)

    def entrar_partida(self, id_partida: int, id_jogador: int) -> EntradaPartidaResponse:
        return entrar_partida(id_partida=id_partida, id_jogador=id_jogador)

    def sair_partida(self, id_partida: int, id_jogador: int) -> SaidaPartidaResponse:
        return sair_partida(id_partida=id_partida, id_jogador=id_jogador)

    def iniciar_partida(self, id_partida: int, id_jogador: int) -> InicioPartidaResponse:
        return iniciar_partida(id_partida=id_partida, id_jogador=id_jogador)

    def apurar_vencedor_partida(self, id_partida: int) -> VencedorPartidaResponse:
        return apurar_vencedor_partida(id_partida=id_partida)

    def listar_ranking(self, limite: int | None = None) -> list[ItemRankingResponse]:
        return listar_ranking(limite=limite)


facade = PokerFacade()
