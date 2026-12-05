import re
from pydantic import BaseModel, Field, field_validator

EMAIL_REGEX = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")


def validar_formato_email(v: str) -> str:
    v = v.strip().lower()
    if not EMAIL_REGEX.match(v):
        raise ValueError("Formato de e-mail inválido.")
    return v


def validar_senha_forte(v: str) -> str:
    if len(v) < 6:
        raise ValueError("A senha deve ter no mínimo 6 caracteres.")
    if not re.search(r"[A-Z]", v):
        raise ValueError("A senha deve conter pelo menos uma letra maiúscula.")
    if not re.search(r"[0-9]", v):
        raise ValueError("A senha deve conter pelo menos um número.")
    if not re.search(r"[^a-zA-Z0-9]", v):
        raise ValueError("A senha deve conter pelo menos um caractere especial (ex: @, #, $, !, etc.).")
    return v


class Jogador(BaseModel):
    id: int = Field(..., description="Identificador único gerado para o jogador.")
    nome: str
    email: str
    username: str
    avatar: str
    saldo: float = Field(default=1000.0, ge=0, description="Saldo inicial de fichas para apostas.")
    ativo: bool = True
    senha_hash: str | None = Field(default=None, exclude=True, repr=False, description="Hash da senha, nunca devolvido nas respostas.")


class CadastroJogadorRequest(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100, examples=["Khalil Angelim"], description="Nome completo do jogador.")
    email: str = Field(..., examples=["khalil@poker.com"], description="E-mail único para login.")
    username: str = Field(..., min_length=3, max_length=30, examples=["khalil_pro"], description="Username único para exibição nas partidas.")
    senha: str = Field(..., min_length=6, examples=["SenhaSegura@123"], description="Senha de acesso (mínimo 6 caracteres, 1 maiúscula, 1 número e 1 caractere especial).")
    avatar: str | None = Field(default="avatar_padrao.png", examples=["avatar_padrao.png"], description="Nome ou URL do avatar escolhido.")

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Nome deve ter no mínimo 2 caracteres.")
        return v

    @field_validator("email")
    @classmethod
    def validar_email(cls, v: str) -> str:
        return validar_formato_email(v)

    @field_validator("username")
    @classmethod
    def validar_username(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3:
            raise ValueError("Username deve ter no mínimo 3 caracteres.")
        return v

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, v: str) -> str:
        return validar_senha_forte(v)


class CadastroJogadorResponse(BaseModel):
    sucesso: bool
    mensagem: str
    idJogador: int | None = None
    nome: str | None = None
    email: str | None = None
    username: str | None = None
    avatar: str | None = None
    saldo: float | None = None
