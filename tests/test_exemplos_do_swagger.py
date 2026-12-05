import pytest

from app.modules.autenticacao.sessao import GerenciadorSessao
from app.modules.estatisticas.services import resetar_ranking
from app.modules.lobby import services as lobby_services
from app.modules.motorpartida import services as motor_services
from app.modules.usuarios import services as usuarios_services
from app.modules.usuarios.schemas import Jogador


@pytest.fixture(autouse=True)
def estado_inicial_da_api():
    usuarios_services.jogadores.clear()
    usuarios_services.jogadores.update(
        {
            10: Jogador(id=10, nome="Carlos Silva", email="carlos@poker.com", username="carlos_poker", avatar="avatar1.png", saldo=1500.0),
            20: Jogador(id=20, nome="Ana Souza", email="ana@poker.com", username="ana_poker", avatar="avatar2.png", saldo=2000.0),
        }
    )
    usuarios_services._proximo_id = 100
    lobby_services.partidas.clear()
    lobby_services.partidas.update(lobby_services.criar_partidas_exemplo())
    motor_services.distribuicoes.clear()
    resetar_ranking()
    GerenciadorSessao.reiniciar()
    yield
    resetar_ranking()
    GerenciadorSessao.reiniciar()


def exemplo_do_corpo(especificacao, operacao, token):
    if "requestBody" not in operacao:
        return None
    referencia = operacao["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    propriedades = especificacao["components"]["schemas"][referencia.split("/")[-1]]["properties"]
    corpo = {nome: campo["examples"][0] for nome, campo in propriedades.items() if "examples" in campo}
    if "token" in propriedades:
        corpo["token"] = token
    return corpo


def executar_exemplo(client, especificacao, caminho, metodo, operacao, token):
    url = caminho
    parametros = {}
    for parametro in operacao.get("parameters", []):
        valor = parametro["schema"]["examples"][0]
        if parametro["in"] == "path":
            url = url.replace("{" + parametro["name"] + "}", str(valor))
        else:
            parametros[parametro["name"]] = valor
    corpo = exemplo_do_corpo(especificacao, operacao, token)
    return client.request(metodo.upper(), url, params=parametros, json=corpo)


def test_exemplos_do_swagger_funcionam_na_ordem_da_pagina(client):
    especificacao = client.get("/openapi.json").json()
    token = None
    falhas = []
    ultima_resposta = {}

    for caminho, metodos in especificacao["paths"].items():
        for metodo, operacao in metodos.items():
            resposta = executar_exemplo(client, especificacao, caminho, metodo, operacao, token)
            dados = resposta.json()
            if isinstance(dados, dict) and dados.get("token"):
                token = dados["token"]
            if resposta.status_code >= 300:
                falhas.append((metodo.upper(), caminho, resposta.status_code, dados))
            ultima_resposta[caminho] = dados

    assert falhas == []
    assert ultima_resposta["/poker/{idPartida}/vencedor"]["sucesso"] is True
    assert len(ultima_resposta["/poker/ranking"]) == 2


def test_cadastro_aparece_antes_do_login_no_swagger(client):
    caminhos = list(client.get("/openapi.json").json()["paths"])

    assert caminhos.index("/poker/cadastro") < caminhos.index("/poker/auth/login")
