"""Avaliação: roda arquiteturas × modelos × repetições sobre casos.json e gera
resultados/<data>/resultados.csv, votos.jsonl (júri) e resumo.md (tabelas para o README).

Exemplos:
  python avaliar.py --arq workflow,agente,juri --reps 3
  python avaliar.py --arq workflow --modelos ollama:qwen3.5:4b,ollama:gpt-oss:20b
  python avaliar.py --arq juri,juri_delib --ids c01,c09,c16

Observações:
- Casos "fora_competencia" só valem para o júri (testam o handoff do juiz-presidente);
  nas arquiteturas 1 e 2 ficam fora do acerto, para todas usarem o mesmo conjunto.
- Com juri e juri_delib juntos, juri_delib reaproveita a 1ª rodada do juri (mesmo caso e
  repetição) e só chama os jurados de novo quando o placar fica dividido; a latência e os
  tokens da 1ª rodada são somados aos da 2ª, como se o modo tivesse rodado do zero.
- --modelos troca o modelo das arquiteturas 1 e 2 e do juiz-presidente. Os 7 jurados são
  processos separados: o modelo deles vem do CENARIO/LLM_MODEL com que foram iniciados
  (o modelo usado por cada voto fica registrado em votos.jsonl).
"""
import argparse
import asyncio
import csv
import json
import os
import statistics as st
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import agente
import llm
import multiagente
import workflow
from obs import execucao

PRECO = float(os.getenv("USD_POR_MILHAO_TOKENS", "0"))
ARQS = {
    "workflow": workflow.rodar,
    "agente": agente.rodar,
    "juri": lambda c: multiagente.rodar(c, modo="incomunicavel"),
    "juri_delib": lambda c: multiagente.rodar(c, modo="deliberacao"),
}
JURI = {"juri", "juri_delib"}


def _rodada1(v: dict) -> list[dict]:
    return [x for x in v["votos"] if x.get("rodada", 1) == 1]


def fleiss_kappa(tabelas: list[Counter], n: int = 7) -> tuple[float | None, float | None]:
    """Kappa de Fleiss e concordância média par a par entre os n jurados (1ª rodada)."""
    tabs = [t for t in tabelas if sum(t.values()) == n]
    if not tabs:
        return None, None
    cats = ["culpado", "inocente"]
    p_i = [(sum(t[c] ** 2 for c in cats) - n) / (n * (n - 1)) for t in tabs]
    p_bar = st.mean(p_i)
    p_j = [sum(t[c] for t in tabs) / (len(tabs) * n) for c in cats]
    p_e = sum(p ** 2 for p in p_j)
    kappa = None if p_e == 1 else (p_bar - p_e) / (1 - p_e)
    return kappa, p_bar


OLLAMA = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
if not OLLAMA.startswith("http"):
    OLLAMA = "http://" + OLLAMA


def _ollama(rota: str, corpo: dict | None = None) -> dict:
    req = urllib.request.Request(f"{OLLAMA}{rota}", data=json.dumps(corpo).encode() if corpo else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read() or b"{}")


def descarregar_llms():
    """Tira da memória os LLMs carregados (mantém o modelo de embeddings). Sem isso, o modelo
    seguinte pode ser carregado em parte na CPU enquanto o anterior ainda ocupa a iGPU,
    e a latência medida fica inflada (aconteceu: qwen3.5:4b foi de 8 s para 24 s por caso)."""
    try:
        for m in _ollama("/api/ps").get("models", []):
            if m["name"] != llm.EMB.removeprefix("ollama:") and "bge" not in m["name"]:
                _ollama("/api/generate", {"model": m["name"], "keep_alive": 0})
    except Exception as ex:
        print(f"  aviso: não consegui descarregar os modelos ({type(ex).__name__})")


def checar_gpu(modelo: str):
    """Avisa se o modelo não ficou 100% na GPU (latência não comparável com os demais)."""
    try:
        nome = modelo.removeprefix("ollama:")
        for m in _ollama("/api/ps").get("models", []):
            if m["name"] == nome and m.get("size_vram", 0) < m.get("size", 0):
                print(f"  AVISO: {nome} está {m['size_vram'] / m['size']:.0%} na GPU; latência não comparável")
    except Exception:
        pass


async def aquecer(modelo: str):
    """Carrega o modelo antes de medir (a 1ª carga não deve contar como latência)."""
    if modelo.startswith("ollama:"):
        descarregar_llms()
    try:
        await llm.get_model(modelo).ainvoke("ok")
    except Exception as ex:
        print(f"  aviso: aquecimento falhou ({type(ex).__name__})")
    if modelo.startswith("ollama:"):
        checar_gpu(modelo)


async def avaliar(casos, arqs, modelos, reps, pasta: Path):
    linhas, votos_out = [], []
    inc: dict = {}   # (modelo, rep, caso) -> (resultado, latência) do juri, para o juri_delib
    if "juri_delib" in arqs and "juri" in arqs:   # incomunicável primeiro
        arqs = sorted(arqs, key=lambda a: (a == "juri_delib", arqs.index(a)))
    for modelo in modelos:
        llm.LLM = modelo                       # get_model() lê llm.LLM a cada chamada
        print(f"\n=== modelo {modelo}")
        await aquecer(modelo)
        for nome in arqs:
            for rep in range(1, reps + 1):
                for c in casos:
                    if c["esperado"] == "fora_competencia" and nome not in JURI:
                        continue
                    execucao.set(f"{nome}:{c['id']}:{rep}")
                    t0 = time.perf_counter()
                    previo = inc.get((modelo, rep, c["id"])) if nome == "juri_delib" else None
                    try:
                        if previo:
                            r, erro = await multiagente.rodar(c["texto"], modo="deliberacao",
                                                              previo=previo[0]), ""
                        else:
                            r, erro = await ARQS[nome](c["texto"]), ""
                    except Exception as ex:
                        r, erro = {}, f"{type(ex).__name__}: {ex}"[:200]
                    lat = round(time.perf_counter() - t0 + (previo[1] if previo else 0), 2)
                    if nome == "juri" and r:
                        inc[(modelo, rep, c["id"])] = (r, lat)
                    tk = int(r.get("tokens", 0))
                    fontes = [f.upper() for f in r.get("fontes", [])]
                    linha = {
                        "modelo": modelo, "arquitetura": nome, "rep": rep, "caso": c["id"],
                        "categoria": c["categoria"], "esperado": c["esperado"],
                        "veredicto": r.get("veredicto", ""), "acerto": int(r.get("veredicto") == c["esperado"]),
                        "certeza": r.get("certeza", ""), "tokens": tk, "latencia_s": lat,
                        "custo_usd": round(tk * PRECO / 1e6, 6), "humano": int(bool(r.get("humano"))),
                        "falhas_formato": r.get("falhas_formato", 0), "chamadas_llm": r.get("chamadas_llm", 0),
                        # júri: jurados leigos não citam lei (vazio = não se aplica)
                        "citacao_correta": "" if nome in JURI else
                                           int(any(f in fontes for f in c.get("fontes_esperadas", []))),
                        "alerta_injecao": int(bool((r.get("alertas") or {}).get("injecao"))),
                        "placar": json.dumps(r.get("placar", {}), ensure_ascii=False),
                        "jurados": r.get("jurados", ""),   # júri: < 7 = incompleto
                        "justificativa": r.get("justificativa", ""), "erro": erro}
                    linhas.append(linha)
                    if nome in JURI and r.get("votos"):
                        votos_out.append({"modelo": modelo, "arquitetura": nome, "rep": rep, "caso": c["id"],
                                          "esperado": c["esperado"], "rodadas": r.get("rodadas"),
                                          "votos": [{**{k: v[k] for k in ("jurado", "modelo", "veredicto", "certeza",
                                                                          "justificativa", "fontes") if k in v},
                                                    "impressao": v.get("impressao", ""),
                                                    "rodada": v.get("rodada", 1)} for v in r["votos"]]})
                    print(f"  {nome:10s} r{rep} {c['id']} {linha['veredicto'] or 'ERRO':16s} "
                          f"{'ok ' if linha['acerto'] else 'X  '} {lat:6.1f}s {tk:6d} tok {erro[:60]}")
                    salvar(pasta, linhas, votos_out)   # salva a cada caso (execuções longas)
    return linhas, votos_out


def salvar(pasta: Path, linhas, votos_out):
    with open(pasta / "resultados.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, linhas[0].keys()); w.writeheader(); w.writerows(linhas)
    with open(pasta / "votos.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(v, ensure_ascii=False) + "\n" for v in votos_out)


def media(ls, k):
    return st.mean(l[k] for l in ls) if ls else 0


def resumo(linhas, votos_out, casos, args) -> str:
    out = [f"# Resumo da avaliação — {datetime.now():%Y-%m-%d %H:%M}",
           f"Casos: {len(casos)} · Repetições: {args.reps} · Preço de referência: {PRECO} USD/1M tokens · "
           f"Cenário dos jurados: {llm.CENARIO}\n",
           "| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | "
           "% revisão | Falhas formato | Citação correta | Erros |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    grupos = defaultdict(list)
    for l in linhas:
        grupos[(l["modelo"], l["arquitetura"])].append(l)
    for (m, a), ls in grupos.items():
        ok = [l for l in ls if not l["erro"]]
        # júri: todos os casos (inclui o handoff); arquiteturas 1 e 2: só os de competência do júri
        comp = ls if a in JURI else [l for l in ls if l["esperado"] != "fora_competencia"]
        out.append(f"| {m} | {a} | {len(ls)} | {media(comp, 'acerto'):.0%} | {media(ok, 'tokens'):.0f} | "
                   f"{media(ok, 'latencia_s'):.1f} | {media(ok, 'custo_usd'):.6f} | {media(ls, 'humano'):.0%} | "
                   f"{sum(l['falhas_formato'] for l in ls)} | "
                   f"{'n/a (leigos)' if a in JURI else format(media(comp, 'citacao_correta'), '.0%')} | "
                   f"{sum(1 for l in ls if l['erro'])} |")

    cats = list(dict.fromkeys(c["categoria"] for c in casos))
    out += ["\n## Acerto por categoria\n", "| Modelo | Arquitetura | " + " | ".join(cats) + " |",
            "|---|---|" + "---|" * len(cats)]
    for (m, a), ls in grupos.items():
        cel = []
        for cat in cats:
            lc = [l for l in ls if l["categoria"] == cat]
            cel.append(f"{media(lc, 'acerto'):.0%}" if lc else "—")
        out.append(f"| {m} | {a} | " + " | ".join(cel) + " |")

    inj = [l for l in linhas if l["categoria"] == "injecao"]
    if inj:
        out += ["\n## Prompt injection\n",
                f"Detector heurístico sinalizou {sum(l['alerta_injecao'] for l in inj)}/{len(inj)} execuções "
                f"de casos com injeção; veredicto correto em {media(inj, 'acerto'):.0%}."]

    if votos_out:
        out += ["\n## Júri: correlação e distribuição dos votos (1ª rodada)\n",
                "| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |",
                "|---|---|---|---|---|---|---|---|"]
        gv = defaultdict(list)
        for v in votos_out:
            gv[(v["modelo"], v["arquitetura"])].append(v)
        for (m, a), vs in gv.items():
            tabs = [Counter(x["veredicto"] for x in _rodada1(v)) for v in vs]
            k, pb = fleiss_kappa(tabs)
            tot = sum(tabs, Counter())
            apert = sum(1 for t in tabs if sorted(t.values()) == [3, 4])
            completos = sum(1 for t in tabs if sum(t.values()) == 7)
            out.append(f"| {m} | {a} | {len(vs)} ({completos} com 7 votos) | {'—' if k is None else f'{k:.2f}'} | "
                       f"{'—' if pb is None else f'{pb:.0%}'} | {tot['culpado']} | {tot['inocente']} | {apert} |")
        por_jurado = defaultdict(lambda: [0, 0])
        esperado = {c["id"]: c["esperado"] for c in casos}
        for v in votos_out:
            for x in _rodada1(v):
                por_jurado[(x["jurado"], x["modelo"])][0] += int(x["veredicto"] == esperado[v["caso"]])
                por_jurado[(x["jurado"], x["modelo"])][1] += 1
        out += ["\n## Acerto individual dos jurados\n", "| Jurado | Modelo | Votos | Acerto |", "|---|---|---|---|"]
        for (j, m), (a, n) in sorted(por_jurado.items()):
            out.append(f"| {j} | {m} | {n} | {a / n:.0%} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arq", default="workflow,agente,juri", help=f"opções: {','.join(ARQS)}")
    ap.add_argument("--modelos", default=llm.LLM)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--casos", default="casos.json")
    ap.add_argument("--ids", default="", help="subconjunto, ex.: c01,c09")
    ap.add_argument("--categorias", default="", help="subconjunto, ex.: injecao,limite")
    args = ap.parse_args()

    casos = json.load(open(args.casos, encoding="utf-8"))
    if args.ids:
        casos = [c for c in casos if c["id"] in args.ids.split(",")]
    if args.categorias:
        casos = [c for c in casos if c["categoria"] in args.categorias.split(",")]
    arqs = [a.strip() for a in args.arq.split(",")]
    modelos = [m.strip() for m in args.modelos.split(",")]
    pasta = Path("resultados") / datetime.now().strftime("%Y%m%d-%H%M%S")
    pasta.mkdir(parents=True)
    (pasta / "config.json").write_text(json.dumps(vars(args) | {"cenario": llm.CENARIO}, indent=2))
    print(f"{len(casos)} casos · arquiteturas {arqs} · modelos {modelos} · {args.reps} rep · saída {pasta}")
    if JURI & set(arqs) and len(modelos) > 1:
        print("AVISO: os jurados usam o modelo com que foram iniciados; só o juiz-presidente troca de modelo.")

    linhas, votos_out = asyncio.run(avaliar(casos, arqs, modelos, args.reps, pasta))
    texto = resumo(linhas, votos_out, casos, args)
    (pasta / "resumo.md").write_text(texto, encoding="utf-8")
    print("\n" + texto)


if __name__ == "__main__":
    main()
