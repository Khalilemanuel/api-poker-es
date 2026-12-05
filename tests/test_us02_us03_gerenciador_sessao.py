import pytest

from app.modules.autenticacao.sessao import GerenciadorSessao


@pytest.fixture(autouse=True)
def reiniciar_gerenciador():
    GerenciadorSessao.reiniciar()
    yield
    GerenciadorSessao.reiniciar()


def test_obter_instancia_devolve_sempre_o_mesmo_objeto():
    primeira = GerenciadorSessao.obter_instancia()
    segunda = GerenciadorSessao.obter_instancia()

    assert primeira is segunda


def test_construtor_direto_nao_e_permitido():
    with pytest.raises(TypeError):
        GerenciadorSessao()


def test_abrir_sessao_devolve_token_ligado_ao_jogador():
    gerenciador = GerenciadorSessao.obter_instancia()

    token = gerenciador.abrir_sessao(10)

    assert isinstance(token, str)
    assert len(token) == 32
    assert gerenciador.sessao_ativa(token)
    assert gerenciador.jogador_da_sessao(token) == 10


def test_cada_sessao_recebe_um_token_diferente():
    gerenciador = GerenciadorSessao.obter_instancia()

    token_a = gerenciador.abrir_sessao(10)
    token_b = gerenciador.abrir_sessao(10)

    assert token_a != token_b
    assert gerenciador.quantidade_sessoes() == 2


def test_sessao_aberta_e_vista_por_qualquer_acesso_ao_gerenciador():
    token = GerenciadorSessao.obter_instancia().abrir_sessao(20)

    assert GerenciadorSessao.obter_instancia().jogador_da_sessao(token) == 20


def test_encerrar_sessao_invalida_o_token():
    gerenciador = GerenciadorSessao.obter_instancia()
    token = gerenciador.abrir_sessao(10)

    assert gerenciador.encerrar_sessao(token) is True
    assert not gerenciador.sessao_ativa(token)
    assert gerenciador.jogador_da_sessao(token) is None


def test_encerrar_sessao_inexistente_devolve_falso():
    gerenciador = GerenciadorSessao.obter_instancia()

    assert gerenciador.encerrar_sessao("token-inexistente") is False


def test_encerrar_uma_sessao_nao_afeta_as_outras():
    gerenciador = GerenciadorSessao.obter_instancia()
    token_a = gerenciador.abrir_sessao(10)
    token_b = gerenciador.abrir_sessao(20)

    gerenciador.encerrar_sessao(token_a)

    assert not gerenciador.sessao_ativa(token_a)
    assert gerenciador.jogador_da_sessao(token_b) == 20


def test_reiniciar_cria_um_gerenciador_novo_sem_sessoes():
    antigo = GerenciadorSessao.obter_instancia()
    antigo.abrir_sessao(10)

    GerenciadorSessao.reiniciar()
    novo = GerenciadorSessao.obter_instancia()

    assert novo is not antigo
    assert novo.quantidade_sessoes() == 0
