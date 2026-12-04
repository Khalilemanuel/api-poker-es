import secrets


class GerenciadorSessao:
    _instancia: "GerenciadorSessao | None" = None

    def __new__(cls):
        raise TypeError("Use GerenciadorSessao.obter_instancia() para acessar o gerenciador de sessão.")

    @classmethod
    def obter_instancia(cls) -> "GerenciadorSessao":
        if cls._instancia is None:
            instancia = super().__new__(cls)
            instancia._sessoes = {}
            cls._instancia = instancia
        return cls._instancia

    @classmethod
    def reiniciar(cls) -> None:
        cls._instancia = None

    def abrir_sessao(self, id_jogador: int) -> str:
        token = secrets.token_hex(16)
        self._sessoes[token] = id_jogador
        return token

    def encerrar_sessao(self, token: str) -> bool:
        return self._sessoes.pop(token, None) is not None

    def jogador_da_sessao(self, token: str) -> int | None:
        return self._sessoes.get(token)

    def sessao_ativa(self, token: str) -> bool:
        return token in self._sessoes

    def quantidade_sessoes(self) -> int:
        return len(self._sessoes)
