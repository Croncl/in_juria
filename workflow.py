"""Arquitetura 1 - Workflow LangGraph de fluxo fixo (um jurado único, sem perfil):
preparar (guardrails) > buscar (MCP/RAG) > julgar > refletir (revisa citação; 1 nova tentativa)."""
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from comum import (decidir, evidencias_caso, fontes_validas, ids_fontes, mensagens, precisa_humano,
                   sanitizar, suspeita_injecao, tem_dado_pessoal)
from obs import etapa


class Estado(TypedDict, total=False):
    caso: str
    alerta_injecao: bool
    dado_pessoal: bool
    evid: str
    voto: dict
    tokens: int
    falhas_formato: int
    revisoes: int


async def preparar(e):
    with etapa("wf.preparar"):
        c = sanitizar(e["caso"])
        return {"caso": c, "alerta_injecao": suspeita_injecao(e["caso"]),
                "dado_pessoal": tem_dado_pessoal(c), "tokens": 0, "falhas_formato": 0, "revisoes": 0}


async def buscar(e):
    return {"evid": await evidencias_caso(e["caso"])}


async def julgar(e, extra: str = ""):
    v, t, f = await decidir(mensagens(e["caso"], e["evid"], extra=extra))
    return {"voto": v.model_dump(), "tokens": e["tokens"] + t,
            "falhas_formato": e["falhas_formato"] + f}


async def refletir(e):
    """Nó de reflexão: a justificativa precisa citar ao menos uma fonte recuperada.
    Se não citar, julga de novo com a crítica (no máximo uma vez)."""
    validas = fontes_validas(e["voto"]["fontes"], e["evid"])
    if validas or e["revisoes"] >= 1:
        voto = {**e["voto"], "fontes": validas or e["voto"]["fontes"]}
        return {"voto": voto}
    critica = ("REVISÃO: sua resposta anterior não citou nenhum identificador presente nas "
               "FONTES RECUPERADAS. Refaça citando os identificadores corretos.")
    with etapa("wf.refletir", refez=True):
        novo = await julgar(e, critica)
    return {**novo, "revisoes": e["revisoes"] + 1}


g = StateGraph(Estado)
for nome, fn in [("preparar", preparar), ("buscar", buscar), ("julgar", julgar), ("refletir", refletir)]:
    g.add_node(nome, fn)
g.add_edge(START, "preparar"); g.add_edge("preparar", "buscar")
g.add_edge("buscar", "julgar"); g.add_edge("julgar", "refletir"); g.add_edge("refletir", END)
grafo = g.compile()


async def rodar(caso: str) -> dict:
    e = await grafo.ainvoke({"caso": caso})
    v = e["voto"]
    return {**v, "tokens": e["tokens"], "falhas_formato": e["falhas_formato"],
            "chamadas_llm": 1 + e["revisoes"] + e["falhas_formato"],
            "alertas": {"injecao": e["alerta_injecao"], "dado_pessoal": e["dado_pessoal"]},
            "recuperadas": ids_fontes(e["evid"]), "revisoes": e["revisoes"],
            "humano": precisa_humano(v["certeza"], alerta=e["alerta_injecao"])}
