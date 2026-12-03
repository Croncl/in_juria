"""Avaliação da busca (RAG), sem chamar o LLM: as fontes esperadas de cada caso aparecem
entre as fontes recuperadas? Compara a busca simples (só a narrativa) com a busca por quesito.

Uso (com o servidor MCP no ar):  python -m rag.avaliar_busca
"""
import asyncio
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import comum  # noqa: E402

ID = re.compile(r"\[([A-Z]+-[0-9A-Z-]+)\]")


async def medir(casos, modo: str):
    comum.BUSCA = modo
    por_cat = defaultdict(lambda: [0, 0])
    completos, tamanhos = 0, []
    for c in casos:
        ev = await comum.evidencias_caso(comum.sanitizar(c["texto"]))
        achou = set(ID.findall(ev)) & set(c["fontes_esperadas"])
        por_cat[c["categoria"]][0] += len(achou)
        por_cat[c["categoria"]][1] += len(c["fontes_esperadas"])
        completos += len(achou) == len(c["fontes_esperadas"])
        tamanhos.append(len(ev))
    h = sum(a for a, _ in por_cat.values()); t = sum(b for _, b in por_cat.values())
    return h, t, completos, sum(tamanhos) / len(tamanhos) / 4, por_cat


async def main():
    arq = Path(__file__).resolve().parent.parent / os.getenv("CASOS", "casos.json")
    casos = [c for c in json.loads(arq.read_text(encoding="utf-8"))
             if c["categoria"] != "fora_competencia"]
    linhas = []
    for modo in ["simples", "quesitos"]:
        h, t, comp, tok, cat = await medir(casos, modo)
        linhas.append((modo, h, t, comp, tok, cat))
    cats = list(linhas[0][5])
    print("| Busca | Cobertura | Casos com todas as fontes | Tokens de fontes/caso | "
          + " | ".join(cats) + " |")
    print("|---" * (4 + len(cats)) + "|")
    for modo, h, t, comp, tok, cat in linhas:
        print(f"| {modo} | {h}/{t} ({h / t:.0%}) | {comp}/{len(casos)} | ~{tok:.0f} | "
              + " | ".join(f"{cat[c][0]}/{cat[c][1]}" for c in cats) + " |")


if __name__ == "__main__":
    asyncio.run(main())
