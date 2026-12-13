# IN-JÚR-IA no Hugging Face Spaces (SDK Docker) ou em qualquer host com Docker.
# Um container só: Ollama (apenas os embeddings bge-m3), servidor MCP, Streamlit e os 7 jurados A2A
# (subidos pela barra lateral).
# Os modelos que julgam vêm de uma API (ex.: Groq): a chave é colada na barra lateral e fica só
# na sessão do navegador. Opcional: chaves do servidor como Secrets do Space (ver README).
#
#   docker build -t injuria .
#   docker run -p 7860:7860 injuria            ->  http://localhost:7860

FROM ollama/ollama:latest AS ollama

FROM python:3.12-slim
COPY --from=ollama /usr/bin/ollama /usr/bin/ollama
COPY --from=ollama /usr/lib/ollama /usr/lib/ollama

# Spaces roda o container como o usuário 1000
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    OLLAMA_MODELS=/home/user/ollama \
    OLLAMA_HOST=127.0.0.1:11434 \
    PYTHONUNBUFFERED=1
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user . .

# Embeddings e índice do RAG prontos na imagem: o container sobe rápido e sem baixar nada.
RUN (ollama serve > /tmp/ollama.log 2>&1 &) \
    && for i in $(seq 30); do ollama list > /dev/null 2>&1 && break; sleep 1; done \
    && ollama pull bge-m3 \
    && python -m rag.ingestao

# Padrões do deploy (sobrescrevíveis por Variables/Secrets do Space):
# modelo por API, juiz-presidente no mesmo modelo, jurados em paralelo.
ENV LLM_MODEL=groq:openai/gpt-oss-20b \
    JUIZ_PRESIDENTE_MODEL= \
    EMB_MODEL=ollama:bge-m3 \
    CENARIO=A \
    PARALELO=1

EXPOSE 7860
CMD ["bash", "deploy/iniciar.sh"]
