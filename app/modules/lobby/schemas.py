from pydantic import BaseModel, Field


class Partida(BaseModel):
    id: int
    jogadores: list[int] = Field(default_factory=list)
    max_jogadores: int = Field(6, ge=2)
    iniciada: bool = False
    id_criador: int | None = None


class EntradaPartidaResponse(BaseModel):
    sucesso: bool
    mensagem: str
    idPartida: int
    idJogador: int


class SaidaPartidaResponse(BaseModel):
    sucesso: bool
    mensagem: str
    idPartida: int
    idJogador: int


class PartidaAbertaResponse(BaseModel):
    id: int = Field(..., description="Identificador único da partida.", examples=[1])
    participantesAtuais: int = Field(..., description="Quantidade de participantes atualmente na mesa.", examples=[1])
    numeroMaximoPermitidos: int = Field(..., description="Número máximo de participantes permitidos na mesa.", examples=[6])
    jogadores: list[int] = Field(default_factory=list, description="Lista dos IDs dos jogadores atualmente na mesa.", examples=[[20]])

    @classmethod
    def from_partida(cls, partida: Partida) -> "PartidaAbertaResponse":
        return cls(
            id=partida.id,
            participantesAtuais=len(partida.jogadores),
            numeroMaximoPermitidos=partida.max_jogadores,
            jogadores=list(partida.jogadores),
        )

