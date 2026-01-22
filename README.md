# Analisador de Currículos (RAG System)

Este projeto é um sistema especializado em **Recrutamento e Seleção** baseado em Retrieval-Augmented Generation (RAG). Ele permite fazer upload de currículos (PDFs) e realizar consultas detalhadas sobre o perfil dos candidatos usando o modelo **Gemini da Google** via LangChain.

A aplicação é dividida em duas partes:
1.  **Backend (Python/Flask):** API que gerencia o upload de documentos, a criação do banco de dados vetorial (ChromaDB) e a consulta ao LLM (LangChain/Google GenAI).
2.  **Frontend (React/JavaScript):** Interface de usuário para interação com a API.

O projeto é configurado para ser executado facilmente usando **Docker Compose**.

## 1. Pré-requisitos

Para rodar o projeto localmente, você precisa ter instalado:

*   **Git:** Para clonar o repositório.
*   **Docker:** Para gerenciar os contêineres da aplicação.
*   **Docker Compose:** Para orquestrar o backend e o frontend.

## 2. Configuração Inicial

### 2.1. Clonar o Repositório

Abra seu terminal e clone o projeto do GitHub:

```bash
git clone https://github.com/LucasMoreiraLana/rag-project.git
cd rag-project
```

### 2.2. Obter Chave de API do Google Gemini

O projeto utiliza o modelo Gemini da Google. Você precisará de uma chave de API.

1.  Acesse o [Google AI Studio](https://ai.google.dev/gemini-api/docs/api-key).
2.  Crie sua chave de API.

### 2.3. Configurar Variáveis de Ambiente

O backend requer variáveis de ambiente para funcionar, incluindo a chave de API.

1.  Crie um arquivo chamado `.env` dentro da pasta `backend` do projeto.
2.  Copie o conteúdo do arquivo `backend/.env.example` (ou o que foi fornecido) para o novo arquivo `.env`.

**Conteúdo de `backend/.env` (Exemplo):**

```env
# Google API Configuration
GOOGLE_API_KEY={SUA_CHAVE_DE_API_AQUI}

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=uma_chave_secreta_qualquer

# Database Configuration
PASTA_BASE=base
PASTA_DB=db

# Embedding Model
EMBEDDING_MODEL=text-embedding-004

# LLM Configuration
LLM_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0

# Retriever Configuration
RETRIEVER_K=3

# Text Splitter Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000

# Upload Configuration
MAX_FILE_SIZE=10485760

# Server Configuration
HOST=0.0.0.0
PORT=5000
```

3.  Substitua `{SUA_CHAVE_DE_API_AQUI}` pela chave de API que você obteve no passo 2.2.

## 3. Execução do Projeto

Com o Docker e o Docker Compose instalados e o arquivo `.env` configurado, você pode iniciar a aplicação com um único comando na pasta raiz do projeto (`rag-project`).

1.  Execute o comando para construir as imagens e iniciar os contêineres:

    ```bash
    docker-compose up --build
    ```

    *   O parâmetro `--build` garante que as imagens do Docker sejam construídas a partir dos `Dockerfile`s, instalando todas as dependências necessárias.

2.  Aguarde a conclusão da construção e o início dos serviços.

## 4. Acesso à Aplicação

O frontend estará acessível no seu navegador:

*   **URL:** `http://localhost:3000`

## 5. Uso do Analisador de Currículos

1.  **Upload de Currículos:** Na interface, faça o upload dos arquivos PDF dos candidatos. O backend irá processá-los e criar um banco de dados vetorial.
2.  **Análise:** Após o processamento, você pode fazer perguntas como "Quais candidatos têm experiência com Python?" ou "Resuma as principais habilidades do Lucas". O sistema está configurado para responder **apenas** sobre o conteúdo dos currículos fornecidos.
3.  **Limpar:** Há um endpoint de limpeza (`/clear`) que pode ser acessado via interface (se implementado) ou diretamente via API para remover todos os documentos e o banco de dados vetorial.

---

**Estrutura de Pastas:**

```
rag-project/
├── backend/
│   ├── app.py
│   ├── consultardb.py
│   ├── criar_db.py
│   ├── requirements.txt
│   ├── Dockerfile.backend
│   └── .env  <-- Arquivo de configuração CRÍTICO
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── Dockerfile.frontend
│   └── nginx.conf
└── docker-compose.yml  <-- Arquivo principal de execução
```
