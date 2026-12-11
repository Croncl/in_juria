"""Arquitetura 2 - Agente único com tool calling (create_agent): decide quando e o que buscar."""
import os
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool
from comum import (BASE, chamar_mcp, evidencias, fontes_validas, ids_fontes, precisa_humano, sanitizar,
                   suspeita_injecao, tem_dado_pessoal)
from llm import get_model
from obs import etapa
from schema import Voto

# Limite de passos do grafo (guardrail). Cada rodada de ferramentas gasta 2 passos (modelo +
# ferramentas): 16 = até ~6 rodadas de busca. Com 10, o Gemma 4 26B por API (que busca mais
# que o gemma4:12b local) estourava o limite antes de responder.
MAX_PASSOS = int(os.getenv("MAX_PASSOS", "16"))

INSTRUCOES = BASE + (
    "\n\nVocê tem ferramentas SOMENTE DE LEITURA. Antes de decidir, use `buscar_fontes` "
    "(pode buscar mais de uma vez com consultas diferentes, ex.: 'legítima defesa', "
    "'dúvida sobre autoria'). Use `obter_fonte` para ler um artigo inteiro se precisar. "
    "Nunca decida sem ter buscado ao menos uma vez.")


def _ferramentas(coletado: list[str]):
    @tool
    async def buscar_fontes(consulta: str) -> str:
        """Busca trechos da Constituição, do CPP (rito do júri) e do Código Penal relevantes para a consulta."""
        r = await evidencias(consulta)
        coletado.append(r)
        return r

    @tool
    async def obter_fonte(identificador: str) -> str:
        """Retorna o texto completo de um artigo pelo identificador (ex.: CP-121, CPP-483, CF-5-LVII)."""
        with etapa("mcp.obter_fonte"):
            r = await chamar_mcp("obter_fonte", {"identificador": identificador})
        coletado.append(r)
        return r

    return [buscar_fontes, obter_fonte]


async def rodar(caso: str) -> dict:
    coletado: list[str] = []
    ag = create_agent(get_model(), tools=_ferramentas(coletado), system_prompt=INSTRUCOES,
                      response_format=ToolStrategy(Voto))
    c = sanitizar(caso)
    with etapa("ag.rodar") as info:
        r = await ag.ainvoke({"messages": [{"role": "user", "content": f"<caso>{c}</caso>"}]},
                             {"recursion_limit": MAX_PASSOS})
        msgs = r["messages"]
        info["buscas"] = len(coletado)
    v = r["structured_response"].model_dump()
    tokens = sum((getattr(m, "usage_metadata", None) or {}).get("total_tokens", 0) for m in msgs)
    validas = fontes_validas(v["fontes"], "\n".join(coletado))
    alerta = suspeita_injecao(caso)
    return {**v, "fontes": validas or v["fontes"], "tokens": tokens, "falhas_formato": 0,
            "chamadas_llm": sum(1 for m in msgs if m.type == "ai"), "buscas": len(coletado),
            "recuperadas": ids_fontes("\n".join(coletado)),
            "alertas": {"injecao": alerta, "dado_pessoal": tem_dado_pessoal(c),
                        "sem_busca": not coletado},
            "humano": precisa_humano(v["certeza"], alerta=alerta or not coletado)}
