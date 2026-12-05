import ast
from pathlib import Path

import pytest

PASTA_MODULOS = Path(__file__).resolve().parent.parent / "app" / "modules"
ARQUIVOS_DE_ROTAS = sorted(PASTA_MODULOS.glob("*/routes.py"))
IMPORTACOES_PERMITIDAS = ("fastapi", "app.core.facade", "app.core.exceptions")


def modulos_importados(arquivo: Path) -> list[str]:
    arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
    modulos = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.ImportFrom):
            modulos.append(no.module)
        elif isinstance(no, ast.Import):
            modulos.extend(alias.name for alias in no.names)
    return modulos


def importacao_permitida(modulo: str) -> bool:
    return modulo.startswith(IMPORTACOES_PERMITIDAS) or modulo.endswith(".schemas")


def test_todos_os_modulos_tem_arquivo_de_rotas():
    assert {arquivo.parent.name for arquivo in ARQUIVOS_DE_ROTAS} == {
        "administracao",
        "autenticacao",
        "estatisticas",
        "lobby",
        "motorpartida",
        "usuarios",
    }


@pytest.mark.parametrize("arquivo", ARQUIVOS_DE_ROTAS, ids=lambda arquivo: arquivo.parent.name)
def test_rotas_acessam_o_modelo_somente_pela_fachada(arquivo):
    proibidas = [modulo for modulo in modulos_importados(arquivo) if not importacao_permitida(modulo)]

    assert proibidas == []
