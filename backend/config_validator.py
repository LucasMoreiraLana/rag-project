import os
from dotenv import load_dotenv


def validar_configuracoes():
    load_dotenv()

    erros = []
    avisos = []

    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        erros.append(" GOOGLE_API_KEY não configurada")
    elif api_key == "your_google_api_key_here":
        erros.append(" GOOGLE_API_KEY ainda está com valor de exemplo")
    elif len(api_key) < 30:
        erros.append(" GOOGLE_API_KEY parece inválida (muito curta)")
    else:
        print(f" GOOGLE_API_KEY configurada ({api_key[:10]}...{api_key[-4:]})")

    secret_key = os.getenv('SECRET_KEY')
    if not secret_key:
        avisos.append("  SECRET_KEY não configurada (será gerada automaticamente)")
    elif secret_key == "your_secret_key_here" or secret_key == "generate_with_python_secrets_token_hex_32":
        avisos.append("  SECRET_KEY ainda está com valor de exemplo")
    else:
        print(f" SECRET_KEY configurada")

    embedding_model = os.getenv('EMBEDDING_MODEL', 'text-embedding-004')
    llm_model = os.getenv('LLM_MODEL', 'gemini-2.5-flash')

    print(f" EMBEDDING_MODEL: {embedding_model}")
    print(f" LLM_MODEL: {llm_model}")


    try:
        chunk_size = int(os.getenv('CHUNK_SIZE', '1000'))
        chunk_overlap = int(os.getenv('CHUNK_OVERLAP', '200'))
        retriever_k = int(os.getenv('RETRIEVER_K', '3'))

        if chunk_size < 100:
            avisos.append(f"  CHUNK_SIZE muito pequeno: {chunk_size}")
        if chunk_overlap >= chunk_size:
            erros.append(f" CHUNK_OVERLAP ({chunk_overlap}) deve ser menor que CHUNK_SIZE ({chunk_size})")

        print(f" CHUNK_SIZE: {chunk_size}")
        print(f" CHUNK_OVERLAP: {chunk_overlap}")
        print(f" RETRIEVER_K: {retriever_k}")

    except ValueError as e:
        erros.append(f" Erro em configurações numéricas: {e}")


    flask_env = os.getenv('FLASK_ENV', 'production')
    flask_debug = os.getenv('FLASK_DEBUG', 'False')

    if flask_env == 'development' or flask_debug.lower() == 'true':
        avisos.append(" Aplicação em modo DEBUG - NÃO use em produção!")

    print(f" FLASK_ENV: {flask_env}")
    print(f" FLASK_DEBUG: {flask_debug}")

    allowed_origins = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000')
    if '*' in allowed_origins:
        avisos.append("  CORS configurado para aceitar qualquer origem (*) - risco de segurança!")

    print(f" ALLOWED_ORIGINS: {allowed_origins}")

    host = os.getenv('HOST', '0.0.0.0')
    port = os.getenv('PORT', '5000')

    print(f" HOST: {host}")
    print(f" PORT: {port}")

    if avisos:
        print("\n AVISOS:")
        for aviso in avisos:
            print(f"   {aviso}")

    if erros:
        print("\n ERROS CRÍTICOS:")
        for erro in erros:
            print(f"   {erro}")
        print()
        print("Corrija os erros acima antes de prosseguir!")
        return False, erros

    print("\n Todas as configurações estão válidas!")
    return True, []


def gerar_secret_key():
    import secrets
    return secrets.token_hex(32)
