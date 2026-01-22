import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI
)
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

PASTA_DB = os.getenv('PASTA_DB', 'db')
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'text-embedding-004')
LLM_MODEL = os.getenv('LLM_MODEL', 'gemini-2.5-flash')
LLM_TEMPERATURE = float(os.getenv('LLM_TEMPERATURE', '0'))
RETRIEVER_K = int(os.getenv('RETRIEVER_K', '5'))  # Aumentei de 3 para 5


def realizar_consulta(pergunta):

    try:

        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            print(" GOOGLE_API_KEY não configurada")
            return " Erro: GOOGLE_API_KEY não configurada nas variáveis de ambiente"

        print(f" API Key: {api_key[:10]}...{api_key[-4:]}")


        print(f" Criando embeddings com modelo: {EMBEDDING_MODEL}")
        embeddings = GoogleGenerativeAIEmbeddings(
            model=EMBEDDING_MODEL,
            google_api_key=api_key
        )


        if not os.path.exists(PASTA_DB):
            print(f" Banco '{PASTA_DB}' não encontrado")
            return " Erro: Banco de dados não encontrado. Faça upload de documentos primeiro."

        print(f" Carregando banco vetorial de: {PASTA_DB}")
        db = Chroma(
            persist_directory=PASTA_DB,
            embedding_function=embeddings
        )

        try:
            collection = db._collection
            doc_count = collection.count()
            print(f" Documentos no banco: {doc_count}")

            if doc_count == 0:
                print(" Banco vazio!")
                return " O banco de dados está vazio. Por favor, faça upload de documentos primeiro."
        except Exception as e:
            print(f" Não foi possível contar documentos: {e}")

        retriever = db.as_retriever(
            search_kwargs={"k": RETRIEVER_K}
        )

        docs_relevantes = retriever.invoke(pergunta)
        print(f" Encontrados {len(docs_relevantes)} documentos relevantes")

        if docs_relevantes:
            print("\n Preview dos documentos encontrados:")
            for i, doc in enumerate(docs_relevantes[:2], 1):
                print(f"\n   --- Documento {i} ---")
                preview = doc.page_content[:200].replace('\n', ' ')
                print(f"   {preview}...")
        else:
            print(" Nenhum documento relevante encontrado!")

        llm = ChatGoogleGenerativeAI(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            google_api_key=api_key,
            convert_system_message_to_human=True
        )

        prompt = ChatPromptTemplate.from_template("""
Você é um **Especialista em Recrutamento e Seleção** e sua única função é analisar e responder perguntas sobre os currículos fornecidos no contexto.

Contexto dos currículos:
{context}

Pergunta do usuário:
{question}

Instruções IMPORTANTES:
- Analise CUIDADOSAMENTE todo o contexto fornecido.
- Responda APENAS com informações que estão EXPLICITAMENTE nos currículos fornecidos.
- Se a pergunta do usuário **NÃO** for sobre o conteúdo dos currículos (ex: "Qual a capital da França?", "Me conte uma piada"), você deve responder: "Desculpe, minha função é analisar currículos. Por favor, faça uma pergunta relacionada ao conteúdo dos documentos fornecidos."
- Se a informação estiver no contexto, forneça uma resposta DETALHADA e COMPLETA.
- Use formatação em markdown quando apropriado (listas, negrito).
- Se realmente não houver informação relevante no contexto, diga claramente: "Não encontrei essa informação nos currículos fornecidos."
- Lembre-se que estamos no ano de 2026, cuidado com a noção de datar fornecidas antes do ano atual.

Resposta:
""")

        def format_docs(docs):
            if not docs:
                return "Nenhum documento relevante encontrado."

            formatted = []
            for i, doc in enumerate(docs, 1):
                formatted.append(f"--- Documento {i} ---\n{doc.page_content}\n")

            return "\n".join(formatted)

        chain = (
                {
                    "context": retriever | format_docs,
                    "question": RunnablePassthrough()
                }
                | prompt
                | llm
                | StrOutputParser()
        )

        resposta = chain.invoke(pergunta)

        return resposta

    except Exception as e:
        error_message = str(e)
        print(f"\n ERRO: {error_message}")

        if "API key" in error_message.lower():
            return " Erro: API Key inválida ou não configurada"
        elif "quota" in error_message.lower():
            return " Erro: Limite de quota da API atingido"
        elif "not found" in error_message.lower():
            return " Erro: Recurso não encontrado. Verifique o modelo configurado"
        else:
            return f" Erro ao processar pergunta: {error_message}"