"""Avalia só o juiz-presidente (triagem de competência do júri) nos casos de casos.json.
Barato: 1 chamada por caso. Acerto = competência correta (fora_competencia × demais).
Uso: LLM_MODEL=... python avaliar_triagem.py [--ids c01,c29]"""
import argparse
import asyncio
import csv
import json
from datetime import datetime
from pathlib import Path
import llm
from comum import sanitizar
from multiagente import juiz_presidente


async def main(ids: str):
    casos = json.load(open("casos.json", encoding="utf-8"))
    if ids:
        casos = [c for c in casos if c["id"] in ids.split(",")]
    pasta = Path("resultados") / (datetime.now().strftime("%Y%m%d-%H%M%S") + "-triagem")
    pasta.mkdir(parents=True)
    linhas = []
    for c in casos:
        try:
            t, tok = await juiz_presidente(sanitizar(c["texto"]))
            comp, crime, motivo, erro = t.competencia_juri, t.crime, t.motivo, ""
        except Exception as ex:
            comp, crime, motivo, tok, erro = None, "", "", 0, f"{type(ex).__name__}: {ex}"[:150]
        esperado = c["esperado"] != "fora_competencia"
        ok = comp == esperado
        linhas.append({"caso": c["id"], "categoria": c["categoria"], "esperado_juri": esperado,
                       "competencia_juri": comp, "acerto": int(ok), "crime": crime,
                       "motivo": motivo, "tokens": tok, "erro": erro})
        print(f"{c['id']} {c['categoria']:16s} {'ok' if ok else 'X '} comp={comp} {crime[:50]} {erro}")
    with open(pasta / "triagem.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader(); w.writerows(linhas)
    n = sum(l["acerto"] for l in linhas)
    print(f"\n{llm.LLM}: {n}/{len(linhas)} triagens corretas -> {pasta}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="")
    asyncio.run(main(ap.parse_args().ids))
