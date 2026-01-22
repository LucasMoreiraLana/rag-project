from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import shutil
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from consultardb import realizar_consulta
from criar_db import criar_db


load_dotenv()

app = Flask(__name__)


app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', os.urandom(24).hex())
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 16 * 1024 * 1024))


allowed_origins = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(',')
CORS(app, origins=allowed_origins)


PASTA_BASE = os.getenv('PASTA_BASE', 'base')
ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'pdf').split(','))

# Criar pasta base se não existir
os.makedirs(PASTA_BASE, exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/health', methods=['GET'])
def health():
    """Endpoint de health check"""
    return jsonify({
        "status": "ok",
        "message": "API está rodando",
        "version": "1.0.0"
    }), 200


@app.route('/upload', methods=['POST'])
def upload_files():

    try:
        if 'files' not in request.files:
            print(" Nenhum arquivo no request")
            return jsonify({"error": "Nenhum arquivo enviado"}), 400

        files = request.files.getlist('files')
        print(f" Arquivos recebidos: {len(files)}")

        if not files or files[0].filename == '':
            print(" Lista de arquivos vazia")
            return jsonify({"error": "Nenhum arquivo selecionado"}), 400


        print(f" Limpando pasta '{PASTA_BASE}'")
        for file in os.listdir(PASTA_BASE):
            file_path = os.path.join(PASTA_BASE, file)
            if os.path.isfile(file_path):
                os.unlink(file_path)
                print(f"   Removido: {file}")

        uploaded_files = []
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(PASTA_BASE, filename)
                file.save(filepath)

                size_mb = os.path.getsize(filepath) / (1024 * 1024)
                print(f" Salvo: {filename} ({size_mb:.2f} MB)")
                uploaded_files.append(filename)
            else:
                print(f" Ignorado (não é PDF): {file.filename}")

        if not uploaded_files:
            print(" Nenhum PDF válido")
            return jsonify({"error": "Nenhum PDF válido encontrado"}), 400

        print(f"\n Total de PDFs salvos: {len(uploaded_files)}")
        print("\n Processando documentos e criando banco vetorial...")


        criar_db()


        return jsonify({
            "message": "Documentos processados com sucesso",
            "files": uploaded_files,
            "total": len(uploaded_files)
        }), 200

    except Exception as e:
        print(f"\n ERRO NO UPLOAD: {str(e)}")
        app.logger.error(f"Erro no upload: {str(e)}")
        return jsonify({"error": f"Erro ao processar arquivos: {str(e)}"}), 500


@app.route('/ask', methods=['POST'])
def ask_question():
    try:
        data = request.get_json()

        if not data or 'question' not in data:
            return jsonify({"error": "Pergunta não fornecida"}), 400

        question = data['question']
        print(f"Pergunta: {question}")

        if not question.strip():
            return jsonify({"error": "Pergunta vazia"}), 400

        db_path = os.getenv('PASTA_DB', 'db')
        if not os.path.exists(db_path):
            print(f" Banco '{db_path}' não encontrado")
            return jsonify({
                "error": "Banco de dados não encontrado. Faça upload de documentos primeiro."
            }), 400

        print(" Consultando banco vetorial...")
        answer = realizar_consulta(question)

        print(f" Resposta gerada ({len(answer)} caracteres)")

        return jsonify({
            "question": question,
            "answer": answer
        }), 200

    except Exception as e:
        print(f" ERRO NA CONSULTA: {str(e)}")
        app.logger.error(f"Erro ao processar pergunta: {str(e)}")
        return jsonify({"error": f"Erro ao processar pergunta: {str(e)}"}), 500


@app.route('/clear', methods=['POST'])
def clear_database():
    try:
        if os.path.exists(PASTA_BASE):
            shutil.rmtree(PASTA_BASE)
            os.makedirs(PASTA_BASE)

        db_path = os.getenv('PASTA_DB', 'db')
        if os.path.exists(db_path):
            shutil.rmtree(db_path)

        return jsonify({"message": "Banco de dados limpo com sucesso"}), 200

    except Exception as e:
        app.logger.error(f"Erro ao limpar banco: {str(e)}")
        return jsonify({"error": f"Erro ao limpar banco: {str(e)}"}), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({
        "error": "Arquivo muito grande",
        "max_size_mb": app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
    }), 413


@app.errorhandler(500)
def internal_error(error):
    app.logger.error(f"Erro interno: {str(error)}")
    return jsonify({"error": "Erro interno do servidor"}), 500


if __name__ == '__main__':

    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

    app.run(host=host, port=port, debug=debug)