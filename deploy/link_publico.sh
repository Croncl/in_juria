#!/usr/bin/env bash
# Link público FIXO a partir deste PC (ngrok, domínio estático grátis).
#
# Antes, uma vez: conta em dashboard.ngrok.com, ngrok instalado e
#   ngrok config add-authtoken <SEU_TOKEN>     (fica em ~/.config/ngrok, fora do projeto)
#
# Uso:  bash deploy/link_publico.sh <seu-dominio>.ngrok-free.dev (ou .app)
#
# A interface sobe SEM as chaves de API do .env (variáveis vazias: o .env não as sobrescreve):
# cada visitante cola a própria chave na barra lateral, e ninguém gasta a cota do grupo.
# Só a interface é exposta; MCP, jurados A2A e Ollama ficam em 127.0.0.1. Ctrl+C encerra tudo.
set -euo pipefail
DOMINIO="${1:?uso: bash deploy/link_publico.sh <seu-dominio>.ngrok-free.dev (ou .app)}"
cd "$(dirname "$0")/.."
command -v ngrok > /dev/null || { echo "ngrok não instalado (ver README, seção 11)"; exit 1; }
PY=python; [ -x .venv/bin/python ] && PY=.venv/bin/python

for v in MODELSCOPE_API_KEY GEMINI_API_KEY GROQ_API_KEY OPENROUTER_API_KEY MISTRAL_API_KEY OPENAI_API_KEY \
         FREEAI_API_KEY COMPAT_API_KEY COMPAT_API_URL; do
  export "$v="
done
export JURI_TOKEN="$($PY -c 'import secrets; print(secrets.token_urlsafe(32))')"

mkdir -p logs
if (echo > /dev/tcp/127.0.0.1/8501) 2> /dev/null; then
  echo "Porta 8501 já em uso: pare a interface que está rodando (ela pode ter as chaves do .env)."
  exit 1
fi
$PY -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true \
    --browser.gatherUsageStats false > logs/link_publico.log 2>&1 &
STREAMLIT=$!
trap 'kill $STREAMLIT 2> /dev/null' EXIT

echo "Link público: https://$DOMINIO   (Ctrl+C encerra)"
ngrok http 8501 --url="https://$DOMINIO"
