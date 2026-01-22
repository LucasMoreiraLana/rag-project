import React, { useState } from 'react';
import { Upload, FileText, Search, Trash2, CheckCircle, AlertCircle, Loader } from 'lucide-react';

export default function CurriculumAnalyzer() {
  const [files, setFiles] = useState([]);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);

  const API_URL = window.location.origin + '/api';

  const handleFileUpload = async (e) => {
    const selectedFiles = Array.from(e.target.files);
    setFiles(prev => [...prev, ...selectedFiles]);
    setUploadStatus('pending');
  };

  const removeFile = (index) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  const processDocuments = async () => {
    if (files.length === 0) {
      alert('Adicione pelo menos um arquivo PDF');
      return;
    }

    setIsProcessing(true);
    setUploadStatus('processing');

    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData
      });

      const data = await response.json();

      if (response.ok) {
        setUploadStatus('success');
        setTimeout(() => setUploadStatus(''), 3000);
      } else {
        setUploadStatus('error');
        alert(data.error || 'Erro ao processar documentos');
      }
    } catch (error) {
      setUploadStatus('error');
      alert('Erro ao conectar com o servidor');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleAsk = async () => {
    if (!question.trim()) {
      alert('Digite uma pergunta');
      return;
    }

    setLoading(true);
    setAnswer('');

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      });

      const data = await response.json();

      if (response.ok) {
        setAnswer(data.answer);
      } else {
        setAnswer('Erro: ' + (data.error || 'Não foi possível obter resposta'));
      }
    } catch (error) {
      setAnswer('Erro ao conectar com o servidor. Verifique se a API está rodando.');
    } finally {
      setLoading(false);
    }
  };

  const exampleQuestions = [
    "Quais são as principais habilidades dos candidatos?",
    "Liste os candidatos com experiência em Python",
    "Qual candidato tem mais anos de experiência?",
    "Quem tem formação em Engenharia?"
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            📄 Analisador de Currículos
          </h1>
          <p className="text-gray-600">
            Faça upload de currículos em PDF e consulte informações usando IA
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          {/* Upload Section */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex items-center gap-2 mb-4">
              <Upload className="text-indigo-600" size={24} />
              <h2 className="text-xl font-semibold text-gray-800">Upload de Documentos</h2>
            </div>

            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center mb-4 hover:border-indigo-400 transition">
              <input
                type="file"
                accept=".pdf"
                multiple
                onChange={handleFileUpload}
                className="hidden"
                id="file-upload"
              />
              <label htmlFor="file-upload" className="cursor-pointer">
                <FileText className="mx-auto mb-3 text-gray-400" size={48} />
                <p className="text-gray-600 mb-1">Clique para selecionar PDFs</p>
                <p className="text-sm text-gray-400">ou arraste arquivos aqui</p>
              </label>
            </div>

            {files.length > 0 && (
              <div className="mb-4">
                <h3 className="font-semibold text-gray-700 mb-2">
                  Arquivos selecionados ({files.length}):
                </h3>
                <div className="space-y-2 max-h-40 overflow-y-auto">
                  {files.map((file, index) => (
                    <div key={index} className="flex items-center justify-between bg-gray-50 p-2 rounded">
                      <span className="text-sm text-gray-700 truncate flex-1">
                        {file.name}
                      </span>
                      <button
                        onClick={() => removeFile(index)}
                        className="text-red-500 hover:text-red-700 ml-2"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <button
              onClick={processDocuments}
              disabled={files.length === 0 || isProcessing}
              className="w-full bg-indigo-600 text-white py-3 rounded-lg font-semibold hover:bg-indigo-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition flex items-center justify-center gap-2"
            >
              {isProcessing ? (
                <>
                  <Loader className="animate-spin" size={20} />
                  Processando...
                </>
              ) : (
                <>
                  <CheckCircle size={20} />
                  Processar Documentos
                </>
              )}
            </button>

            {uploadStatus === 'success' && (
              <div className="mt-4 bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded flex items-center gap-2">
                <CheckCircle size={20} />
                <span>Documentos processados com sucesso!</span>
              </div>
            )}

            {uploadStatus === 'error' && (
              <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded flex items-center gap-2">
                <AlertCircle size={20} />
                <span>Erro ao processar documentos</span>
              </div>
            )}
          </div>

          {/* Question Section */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex items-center gap-2 mb-4">
              <Search className="text-indigo-600" size={24} />
              <h2 className="text-xl font-semibold text-gray-800">Consultar Informações</h2>
            </div>

            <div className="mb-4">
              <label className="block text-gray-700 font-medium mb-2">
                Sua pergunta:
              </label>
              <textarea
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ex: Quais candidatos têm experiência em Python?"
                className="w-full border border-gray-300 rounded-lg p-3 focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none"
                rows={4}
              />
            </div>

            <button
              onClick={handleAsk}
              disabled={loading || !question.trim()}
              className="w-full bg-green-600 text-white py-3 rounded-lg font-semibold hover:bg-green-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition flex items-center justify-center gap-2 mb-4"
            >
              {loading ? (
                <>
                  <Loader className="animate-spin" size={20} />
                  Consultando...
                </>
              ) : (
                <>
                  <Search size={20} />
                  Perguntar à IA
                </>
              )}
            </button>

            <div className="mb-4">
              <p className="text-sm text-gray-600 mb-2">Exemplos de perguntas:</p>
              <div className="space-y-1">
                {exampleQuestions.map((q, i) => (
                  <button
                    key={i}
                    onClick={() => setQuestion(q)}
                    className="block w-full text-left text-sm text-indigo-600 hover:text-indigo-800 hover:bg-indigo-50 p-2 rounded transition"
                  >
                    • {q}
                  </button>
                ))}
              </div>
            </div>

            {answer && (
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                <h3 className="font-semibold text-gray-800 mb-2">Resposta:</h3>
                <p className="text-gray-700 whitespace-pre-wrap">{answer}</p>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-8 text-gray-600 text-sm">
          <p>Powered by LangChain + Google Gemini + ChromaDB</p>
        </div>
      </div>
    </div>
  );
}