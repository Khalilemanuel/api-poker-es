from pydantic import BaseModel, Field

from app.modules.motorpartida.cartas import Carta


class InicioPartidaResponse(BaseModel):
    sucesso: bool
    mensagem: str
    idPartida: int
    idJogador: int
    numeroMao: int | None = None
    jogadores: list[int] = Field(default_factory=list)
    cartasPorJogador: int | None = None
    suasCartas: list[Carta] = Field(default_factory=list)


class AvaliacaoJogadorResponse(BaseModel):
    idJogador: int
    cartasJogador: list[Carta]
    melhorMao: list[Carta]
    jogada: str
    categoria: int
    pontos: int


class VencedorPartidaResponse(BaseModel):
    sucesso: bool
    mensagem: str
    idPartida: int
    numeroMao: int | None = None
    empate: bool = False
    vencedores: list[int] = Field(default_factory=list)
    jogadaVencedora: str | None = None
    pontosVencedor: int | None = None
    cartasComunitarias: list[Carta] = Field(default_factory=list)
    avaliacoes: list[AvaliacaoJogadorResponse] = Field(default_factory=list)
