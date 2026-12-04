from app.core.events import registrar_ouvinte_partida_encerrada
from app.modules.estatisticas.observer import RankingObserver
from app.modules.estatisticas.schemas import ItemRankingResponse
from app.modules.usuarios.services import jogadores

ranking_observer = RankingObserver()


def garantir_observer_registrado() -> None:
    registrar_ouvinte_partida_encerrada(ranking_observer)


def resetar_ranking() -> None:
    ranking_observer.limpar()
    garantir_observer_registrado()


def _resolver_identidade_jogador(id_jogador: int) -> tuple[str, str | None]:
    jogador = jogadores.get(id_jogador)
    if jogador is None:
        return f"Jogador {id_jogador}", None
    return jogador.nome, jogador.username


def listar_ranking(limite: int | None = None) -> list[ItemRankingResponse]:
    estatisticas = ranking_observer.obter_estatisticas_ordenadas()
    if limite is not None:
        estatisticas = estatisticas[:limite]

    ranking: list[ItemRankingResponse] = []
    for posicao, estatistica in enumerate(estatisticas, start=1):
        nome, username = _resolver_identidade_jogador(estatistica.id_jogador)
        ranking.append(
            ItemRankingResponse.a_partir_de(
                posicao=posicao,
                estatistica=estatistica,
                nome=nome,
                username=username,
            )
        )
    return ranking


garantir_observer_registrado()
