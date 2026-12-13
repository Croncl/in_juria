#!/usr/bin/env bash
# Publica o commit atual num Space do Hugging Face (SDK Docker).
#
# Antes, uma vez: criar o Space em https://huggingface.co/new-space (SDK: Docker, Blank) e um
# token de escrita em https://huggingface.co/settings/tokens.
#
# Uso:  bash deploy/publicar_hf.sh <usuario>/<nome-do-space>
#       (o git pede usuário e senha: a senha é o token do HF)
#
# O Space precisa de um README com cabeçalho YAML (sdk: docker, app_port). Para não pôr esse
# cabeçalho no README do GitHub, o script publica uma cópia do commit atual (git archive) com o
# cabeçalho acrescentado. Só arquivos versionados vão: .env, índice e logs ficam de fora.
set -euo pipefail
SPACE="${1:?uso: bash deploy/publicar_hf.sh <usuario>/<nome-do-space>}"
RAIZ="$(git -C "$(dirname "$0")/.." rev-parse --show-toplevel)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git -C "$RAIZ" archive HEAD | tar -x -C "$TMP"
rm -rf "$TMP/slides" "$TMP/resultados"          # binários grandes; o Space não precisa
{
  printf -- '---\ntitle: IN-JÚR-IA\nemoji: ⚖️\ncolorFrom: red\ncolorTo: gray\nsdk: docker\napp_port: 7860\npinned: false\n---\n\n'
  cat "$TMP/README.md"
} > "$TMP/README.hf" && mv "$TMP/README.hf" "$TMP/README.md"

cd "$TMP"
git init -q -b main
git add -A
git commit -q -m "Deploy de $(git -C "$RAIZ" rev-parse --short HEAD)"
git push --force "https://huggingface.co/spaces/$SPACE" main
echo "Publicado: https://huggingface.co/spaces/$SPACE (o build leva ~10 min)"
