#!/usr/bin/env bash
# Baixa os modelos do projeto um por vez, com retry.
#
#   ./scripts/baixar_modelos.sh              # todos da lista
#   ./scripts/baixar_modelos.sh gpt-oss:20b  # só os modelos passados
#
# Estratégia por modelo:
#   1) `ollama pull` com limite de tempo por tentativa (download travado não prende o script)
#      e várias tentativas; o Ollama retoma o que já baixou.
#   2) Plano B (só modelos hf.co/...): baixa o .gguf direto do Hugging Face com curl
#      (uma conexão, retoma com -C -) e registra no Ollama com `ollama create`, com o MESMO nome.
#      Obs.: no plano B o Ollama monta o template a partir do GGUF; se o modelo não chamar
#      ferramentas direito, apague-o (ollama rm <nome>) e tente o pull de novo mais tarde.
#
# Variáveis opcionais: TENTATIVAS (padrão 4), TEMPO_MAX (por tentativa, padrão 45m),
#                      GGUF_DIR (padrão /mnt/dados/IA_modelos/gguf)
set -u

MODELOS=(
  qwen3.5:4b
  bge-m3
  gpt-oss:20b
  hf.co/unsloth/GLM-4.7-Flash-GGUF:Q4_K_M
  hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:Q4_K_M
  hf.co/unsloth/Qwen3.5-4B-GGUF:Q4_K_M
  hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q6_K_XL
  hf.co/unsloth/gemma-4-E2B-it-GGUF:Q4_K_M
  hf.co/unsloth/gemma-4-12b-it-GGUF:Q4_K_M
  hf.co/unsloth/Qwen3.5-9B-GGUF:Q8_0
  qwen3.5:9b-mtp-q8_0
  gemma4:12b
)
[ $# -gt 0 ] && MODELOS=("$@")

TENTATIVAS=${TENTATIVAS:-4}
TEMPO_MAX=${TEMPO_MAX:-45m}
GGUF_DIR=${GGUF_DIR:-/mnt/dados/IA_modelos/gguf}
LOG=${LOG:-baixar_modelos.log}

log() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

instalado() {  # nome exato na 1ª coluna do `ollama list` (aceita a tag :latest implícita)
  ollama list 2>/dev/null | awk 'NR>1 {print $1}' | grep -qxF -e "$1" -e "$1:latest"
}

via_pull() {
  local m=$1 t
  for t in $(seq 1 "$TENTATIVAS"); do
    log "pull $m (tentativa $t/$TENTATIVAS)"
    timeout "$TEMPO_MAX" ollama pull "$m" && instalado "$m" && return 0
    log "falhou ou travou; aguardando $((t * 15))s"
    sleep $((t * 15))
  done
  return 1
}

via_gguf() {  # plano B: hf.co/<org>/<repo>:<quant>
  local m=$1 repo quant arq dir url t
  repo=${m#hf.co/}; repo=${repo%%:*}; quant=${m##*:}
  arq=$(curl -sf "https://huggingface.co/api/models/$repo/tree/main" | python3 -c "
import json, sys
q = sys.argv[1].lower()
fs = [f['path'] for f in json.load(sys.stdin)
      if f['path'].endswith('.gguf') and 'mmproj' not in f['path'].lower()
      and f'-{q}.gguf' in f['path'].lower()]
print(fs[0] if len(fs) == 1 else '')" "$quant")
  if [ -z "$arq" ]; then
    log "plano B: não achei um único arquivo .gguf para $quant em $repo (pode ser dividido em partes)"
    return 1
  fi
  dir="$GGUF_DIR/$repo"; mkdir -p "$dir"
  url="https://huggingface.co/$repo/resolve/main/$arq"
  for t in $(seq 1 "$TENTATIVAS"); do
    log "plano B: curl $arq (tentativa $t/$TENTATIVAS)"
    curl -L -C - --fail --retry 20 --retry-delay 10 --retry-all-errors \
         --speed-limit 50000 --speed-time 120 -o "$dir/$arq" "$url" && break
    sleep 15
  done
  [ -s "$dir/$arq" ] || return 1
  printf 'FROM %s\n' "$dir/$arq" > "$dir/Modelfile"
  log "plano B: ollama create $m"
  ollama create "$m" -f "$dir/Modelfile" && instalado "$m"
}

ok=(); falha=()
for m in "${MODELOS[@]}"; do
  if instalado "$m"; then log "já instalado: $m"; ok+=("$m"); continue; fi
  if via_pull "$m"; then ok+=("$m"); log "OK $m"; continue; fi
  if [[ $m == hf.co/* ]] && via_gguf "$m"; then ok+=("$m"); log "OK (plano B) $m"; continue; fi
  falha+=("$m"); log "FALHOU $m"
done

echo; log "instalados: ${#ok[@]} · falharam: ${#falha[@]}"
for m in "${falha[@]}"; do log "  falhou: $m"; done
echo; ollama list
