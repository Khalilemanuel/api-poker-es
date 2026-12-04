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
