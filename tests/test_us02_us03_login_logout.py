import pytest

from app.modules.autenticacao.sessao import GerenciadorSessao
from app.modules.usuarios import services as usuarios_services
from app.modules.usuarios.schemas import Jogador
from app.modules.usuarios.services import gerar_hash_senha

SENHA_CARLOS = "Carlos@123"
SENHA_ANA = "AnaSouza#2026"
SENHA_BRUNO = "Bruno@123"


@pytest.fixture(autouse=True)
def preparar_base():
    usuarios_services.jogadores.clear()
    usuarios_services.jogadores.update(
        {
            10: Jogador(id=10, nome="Carlos Silva", email="carlos@poker.com", username="carlos_poker", avatar="avatar1.png", saldo=1500.0, senha_hash=gerar_hash_senha(SENHA_CARLOS)),
            20: Jogador(id=20, nome="Ana Souza", email="ana@poker.com", username="ana_poker", avatar="avatar2.png", saldo=2000.0, senha_hash=gerar_hash_senha(SENHA_ANA)),
            30: Jogador(id=30, nome="Bruno Lima", email="bruno@poker.com", username="bruno_poker", avatar="avatar3.png", ativo=False, senha_hash=gerar_hash_senha(SENHA_BRUNO)),
        }
    )
    usuarios_services._proximo_id = 100
    GerenciadorSessao.reiniciar()
    yield
    GerenciadorSessao.reiniciar()


def fazer_login(client, email, senha):
    return client.post("/poker/auth/login", json={"email": email, "senha": senha})


def cadastrar(client, email, senha):
    return client.post(
        "/poker/cadastro",
        json={"nome": "Diego Rocha", "email": email, "username": "diego_poker", "senha": senha},
    )


def test_login_com_sucesso_abre_sessao(client):
    resposta = fazer_login(client, "carlos@poker.com", SENHA_CARLOS)
    dados = resposta.json()

    assert resposta.status_code == 200
    assert dados["sucesso"] is True
    assert dados["idJogador"] == 10
    assert GerenciadorSessao.obter_instancia().jogador_da_sessao(dados["token"]) == 10


def test_login_ignora_maiusculas_e_espacos_no_email(client):
    resposta = fazer_login(client, "  Carlos@Poker.com ", SENHA_CARLOS)

    assert resposta.status_code == 200
    assert resposta.json()["idJogador"] == 10


def test_login_com_senha_errada_retorna_401(client):
    resposta = fazer_login(client, "carlos@poker.com", SENHA_ANA)
    dados = resposta.json()

    assert resposta.status_code == 401
    assert dados["sucesso"] is False
    assert dados["token"] is None
    assert GerenciadorSessao.obter_instancia().quantidade_sessoes() == 0


def test_login_com_email_inexistente_retorna_401_com_a_mesma_mensagem(client):
    senha_errada = fazer_login(client, "carlos@poker.com", SENHA_ANA).json()
    email_inexistente = fazer_login(client, "ninguem@poker.com", SENHA_CARLOS)

    assert email_inexistente.status_code == 401
    assert email_inexistente.json()["mensagem"] == senha_errada["mensagem"]


def test_login_de_jogador_sem_senha_retorna_401(client):
    usuarios_services.jogadores[20].senha_hash = None

    resposta = fazer_login(client, "ana@poker.com", SENHA_ANA)

    assert resposta.status_code == 401


def test_login_de_conta_desativada_retorna_403(client):
    resposta = fazer_login(client, "bruno@poker.com", SENHA_BRUNO)

    assert resposta.status_code == 403
    assert resposta.json()["sucesso"] is False
    assert GerenciadorSessao.obter_instancia().quantidade_sessoes() == 0


def test_login_com_dados_em_formato_invalido_retorna_422(client):
    resposta = fazer_login(client, "email-invalido", "123")

    assert resposta.status_code == 422


def test_dois_logins_abrem_duas_sessoes_diferentes(client):
    token_carlos = fazer_login(client, "carlos@poker.com", SENHA_CARLOS).json()["token"]
    token_ana = fazer_login(client, "ana@poker.com", SENHA_ANA).json()["token"]

    assert token_carlos != token_ana
    assert GerenciadorSessao.obter_instancia().quantidade_sessoes() == 2


def test_cadastro_guarda_a_senha_como_hash(client):
    cadastrar(client, "diego@poker.com", "Diego@2026")

    jogador = usuarios_services.jogadores[100]
    assert jogador.senha_hash != "Diego@2026"
    assert jogador.senha_hash == gerar_hash_senha("Diego@2026")


def test_resposta_do_cadastro_nao_mostra_a_senha(client):
    dados = cadastrar(client, "diego@poker.com", "Diego@2026").json()

    assert "senha" not in dados
    assert "senha_hash" not in dados
    assert "senha_hash" not in usuarios_services.jogadores[100].model_dump()


def test_jogador_cadastrado_pela_api_consegue_fazer_login(client):
    cadastrar(client, "diego@poker.com", "Diego@2026")

    resposta = fazer_login(client, "diego@poker.com", "Diego@2026")

    assert resposta.status_code == 200
    assert resposta.json()["idJogador"] == 100


def test_logout_com_sucesso_encerra_a_sessao(client):
    token = fazer_login(client, "carlos@poker.com", SENHA_CARLOS).json()["token"]

    resposta = client.post("/poker/auth/logout", json={"token": token})

    assert resposta.status_code == 200
    assert resposta.json()["sucesso"] is True
    assert not GerenciadorSessao.obter_instancia().sessao_ativa(token)


def test_logout_com_token_inexistente_retorna_401(client):
    resposta = client.post("/poker/auth/logout", json={"token": "token-inexistente"})

    assert resposta.status_code == 401
    assert resposta.json()["sucesso"] is False


def test_logout_duas_vezes_com_o_mesmo_token_retorna_401_na_segunda(client):
    token = fazer_login(client, "carlos@poker.com", SENHA_CARLOS).json()["token"]
    client.post("/poker/auth/logout", json={"token": token})

    resposta = client.post("/poker/auth/logout", json={"token": token})

    assert resposta.status_code == 401


def test_logout_de_um_jogador_nao_encerra_a_sessao_de_outro(client):
    token_carlos = fazer_login(client, "carlos@poker.com", SENHA_CARLOS).json()["token"]
    token_ana = fazer_login(client, "ana@poker.com", SENHA_ANA).json()["token"]

    client.post("/poker/auth/logout", json={"token": token_carlos})

    assert GerenciadorSessao.obter_instancia().jogador_da_sessao(token_ana) == 20
