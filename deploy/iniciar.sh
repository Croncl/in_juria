#!/usr/bin/env bash
# Entrada do container: sobe o Ollama (só embeddings), o MCP e os 7 jurados, depois o Streamlit.
set -euo pipefail
cd "$(dirname "$0")/.."

# Token do júri: sem Secret definido, um aleatório por execução. Só os processos deste
# container o conhecem (todos herdam o ambiente do script).
export JURI_TOKEN="${JURI_TOKEN:-$(python -c 'import secrets; print(secrets.token_urlsafe(32))')}"

ollama serve > /tmp/ollama.log 2>&1 &
for _ in $(seq 60); do ollama list > /dev/null 2>&1 && break; sleep 1; done

mkdir -p logs
python mcp_server.py > logs/mcp.log 2>&1 &
# Os 7 jurados sobem pela barra lateral ("Subir jurados"): assim a interface sabe com que modelo
# eles rodam e bloqueia o júri se o modelo escolhido mudar.

exec streamlit run app.py --server.port "${PORT:-7860}" --server.address 0.0.0.0 \
     --server.headless true --browser.gatherUsageStats false
