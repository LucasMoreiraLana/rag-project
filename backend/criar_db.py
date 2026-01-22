import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

PASTA_BASE = "base"
PASTA_DB = "db"

def carregar_documentos():
    print("Carregando PDFs...")
    loader = PyPDFDirectoryLoader(PASTA_BASE, glob="*.pdf")
    docs = loader.load()
    print(f" {len(docs)} páginas carregadas")
    return docs

def dividir_chunks(documentos):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = splitter.split_documents(documentos)
    print(f" {len(chunks)} chunks criados")
    return chunks

def criar_db():
    try:
        documentos = carregar_documentos()

        if not documentos:
            print(" Nenhum PDF encontrado na pasta 'base'")
            return

        chunks = dividir_chunks(documentos)


        embeddings = GoogleGenerativeAIEmbeddings(
            model="text-embedding-004",
            google_api_key=os.getenv("GOOGLE_API_KEY")  # Adicione esta linha
        )

        print("Criando banco vetorial...")
        Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=PASTA_DB
        )

        print("Banco vetorial criado com sucesso!")

    except Exception as e:
        print(f" Erro ao criar DB: {e}")

if __name__ == "__main__":
    criar_db()

