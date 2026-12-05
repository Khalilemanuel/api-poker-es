# API de Pôquer - Engenharia de Software

Este repositório contém a implementação de uma API RESTful para um sistema de gestão de partidas de Pôquer, desenvolvida como requisito para a disciplina de Engenharia de Software.

## Equipe
- Emanuel Khalil Fernandes Novaes Angelim
- Luiz Henrique Padilha Cavalcante
- Vitor Leite Medrado Cavalcante
- Jair Ribeiro da Silva Junior

## Tecnologias Utilizadas
- **Linguagem:** Python 3
- **Framework:** FastAPI
- **Servidor ASGI:** Uvicorn
- **Testes:** Pytest + HTTPX

## Como executar o projeto localmente

1. **Clonar o repositório:**
   ```bash
   git clone https://github.com/Khalilemanuel/api-poker-es.git
   cd api-poker-es
   ```

2. **Criar e ativar o ambiente virtual:**
   ```bash
   python -m venv .venv
   ```

   No Windows (PowerShell):
   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   No Linux/Mac:
   ```bash
   source .venv/bin/activate
   ```

3. **Instalar as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Executar a API:**
   ```bash
   uvicorn main:app --reload
   ```

5. **Executar os testes unitários:**
   ```bash
   pytest
   ```

## Documentação da API (Swagger)

Com o servidor rodando localmente, acesse no navegador:
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## Rotas da API

Todas as rotas ficam sob o prefixo `/poker`.

| Método | Rota | História |
|---|---|---|
| POST | `/poker/cadastro` | US01 - Cadastro de jogador |
| POST | `/poker/auth/login` | US02 - Login |
| POST | `/poker/auth/logout` | US03 - Logout |
| GET | `/poker/partidasAbertas` | US09 - Consulta de partidas abertas |
| POST | `/poker/{idPartida}/entrar?idJogador=` | US10 - Entrar em uma partida |
| POST | `/poker/{idPartida}/sair?idJogador=` | US11 - Sair de uma partida |
| POST | `/poker/{idPartida}/iniciar?idJogador=` | US12 e US13 - Iniciar a partida e distribuir as cartas |
| POST | `/poker/{idPartida}/vencedor` | US27, US28 e US29 - Contabilizar os pontos e informar o vencedor |
| GET | `/poker/ranking` | US38 - Ranking dos jogadores |

## Padrões de projeto

### Acesso ao modelo via Fachada

A classe `PokerFacade` (`app/core/facade.py`) é o único ponto de acesso ao modelo. Nenhuma rota importa os serviços dos módulos: todas chamam a fachada, que repassa cada operação ao serviço responsável. O teste `tests/test_fachada_unico_acesso_ao_modelo.py` falha se alguma rota voltar a acessar o modelo diretamente.

### Pontos finais e vencedor da rodada via Strategy

Cada jogada do pôquer é uma estratégia concreta (`app/modules/motorpartida/estrategias.py`) que implementa a interface `EstrategiaAvaliacaoMao`:
- Royal Flush;
- Straight Flush;
- Quadra;
- Full House;
- Flush;
- Sequência;
- Trinca;
- Dois Pares;
- Um Par;
- Carta Alta.

O contexto `AvaliadorForcaMao` (`app/modules/motorpartida/avaliador.py`) usa essas estratégias para três coisas:
- achar a melhor mão de 5 cartas de cada jogador;
- contabilizar os pontos;
- decidir o vencedor, com desempate por carta mais alta e empate exato.

Os testes de `tests/test_us27_us28_us29_vencedor_strategy.py` cobrem cada possibilidade de jogo separadamente.

### Padrão escolhido por cada membro

| Membro | História | Padrão | Onde está |
|---|---|---|---|
| Jair Ribeiro | US02 e US03 - Login e logout | Singleton | `app/modules/autenticacao/sessao.py` |
| Emanuel Khalil | US27, US28 e US29 - Força da mão, comparação e vencedor | Strategy | `app/modules/motorpartida/estrategias.py` e `avaliador.py` |
| Luiz Henrique | US38 - Ranking dos jogadores | Observer | `app/core/events.py` e `app/modules/estatisticas/observer.py` |
| Vitor Leite | US11 - Sair de uma mesa | Facade | `app/core/facade.py` |

**Singleton (US02 e US03):** as sessões abertas precisam ser as mesmas para toda a aplicação. Se o login guardasse a sessão em um objeto e o logout procurasse em outro, o logout não a encontraria. O `GerenciadorSessao` tem uma instância única, obtida por `GerenciadorSessao.obter_instancia()`, e o construtor direto é bloqueado. Assim, o login, o logout e qualquer parte que precise saber quem está logado consultam o mesmo lugar.

**Strategy (US27, US28 e US29):** cada jogada virou uma classe com a mesma interface, em vez de uma sequência longa de `if`/`else` dentro do avaliador. Cada possibilidade de jogo é testada sozinha. Uma regra nova entra como uma classe nova, sem mexer no avaliador.

**Observer (US38):** quando uma mão termina, o motor da partida publica o evento `EventoPartidaEncerrada`. O `RankingObserver` está registrado como observador e atualiza sozinho as vitórias, as partidas jogadas e os pontos. O motor da partida não conhece o ranking, então os dois módulos ficam desacoplados. Outras reações ao fim da partida, como histórico ou saldo, podem ser registradas sem mudar o motor.

**Facade (US11):** as rotas não precisam saber como cada módulo funciona por dentro, só a fachada. Se um serviço mudar de nome ou de lugar, só a fachada muda. A saída da mesa foi criada já usando a fachada, e a mesma entrega ligou as demais rotas a ela.

Cada história nova tem o seu arquivo de testes de unidade em `tests/`.
