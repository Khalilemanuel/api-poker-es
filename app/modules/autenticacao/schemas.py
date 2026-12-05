from pydantic import BaseModel, Field, field_validator

from app.modules.usuarios.schemas import validar_formato_email, validar_senha_forte


class Credenciais(BaseModel):
    email: str = Field(..., examples=["khalil@poker.com"], description="E-mail usado no cadastro.")
    senha: str = Field(..., min_length=6, examples=["SenhaSegura@123"], description="Senha cadastrada.")

    @field_validator("email")
    @classmethod
    def validar_email(cls, v: str) -> str:
        return validar_formato_email(v)

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, v: str) -> str:
        return validar_senha_forte(v)


class LogoutRequest(BaseModel):
    token: str = Field(..., description="Token da sessão que será encerrada.")


class LoginResponse(BaseModel):
    sucesso: bool
    mensagem: str
    idJogador: int | None = None
    token: str | None = None


class LogoutResponse(BaseModel):
    sucesso: bool
    mensagem: str
