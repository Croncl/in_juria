"""Servidor MCP próprio (sistema externo). Todas as ferramentas são SOMENTE LEITURA:
nenhuma pune, remove ou publica nada."""
import os
from functools import lru_cache
from fastmcp import FastMCP
from langchain_chroma import Chroma
from llm import get_embeddings
from rag.ingestao import COLECAO, COLECAO_VIV, INDICE, todos_chunks
from rag.vivencias_busca import ordenar

mcp = FastMCP("injuria")
K_MAX = 6


@lru_cache(maxsize=1)
def _db():
    if not INDICE.exists():
        raise RuntimeError("Índice ausente: rode `python -m rag.ingestao`")
    return Chroma(collection_name=COLECAO, persist_directory=str(INDICE),
                  embedding_function=get_embeddings())


@lru_cache(maxsize=1)
def _db_viv():
    return Chroma(collection_name=COLECAO_VIV, persist_directory=str(INDICE),
                  embedding_function=get_embeddings())


@lru_cache(maxsize=1)
def _por_id() -> dict[str, str]:
    d: dict[str, str] = {}
    for c in todos_chunks():
        d[c.metadata["id"]] = d.get(c.metadata["id"], "") + c.page_content + "\n"
    return d


def buscar(consulta: str, k: int = 4) -> str:
    k = max(1, min(int(k), K_MAX))
    res = _db().similarity_search_with_relevance_scores(consulta[:1000], k=k)
    if not res:
        return "NENHUMA FONTE ENCONTRADA. Diga que não encontrou base legal e julgue só pelos fatos."
    return "\n\n".join(f"{d.page_content}\n(fonte: {d.metadata['documento']}; relevância {s:.2f})"
                       for d, s in res)


@mcp.tool()
def buscar_fontes(consulta: str, k: int = 4) -> str:
    """Busca na Constituição, no Código de Processo Penal (rito do júri) e no Código Penal
    (parte geral e crimes dolosos contra a vida) os trechos mais relevantes para a consulta.
    Retorna trechos com identificador (ex.: [CP-25])."""
    return buscar(consulta, k)


@mcp.tool()
def lembrar(jurado: str, caso: str, k: int = 2, etiquetas: list[str] | None = None) -> list[dict]:
    """Devolve as k vivências (lembranças fictícias) do jurado que o caso traz à mente:
    busca híbrida (etiquetas do juiz-presidente + semântica + BM25, rag/vivencias_busca.py).
    Cada item: {id, texto, porque}. São contexto biográfico da persona, não prova nem fonte legal."""
    k = max(1, min(int(k), 3))
    res = _db_viv().similarity_search_with_score(caso[:1000], k=50, filter={"jurado": jurado})
    docs = [{"id": d.metadata["id"], "texto": d.page_content, "temas": d.metadata.get("temas", "")}
            for d, _ in res]
    # Chroma devolve distância (menor = mais parecido): nota semântica = -distância.
    return ordenar(caso[:1000], etiquetas or [], docs, [-dist for _, dist in res], k)


@mcp.tool()
def obter_fonte(identificador: str) -> str:
    """Retorna o texto completo de um artigo pelo identificador (ex.: CP-121, CPP-483, CF-5-LVII)."""
    return _por_id().get(identificador.strip().upper(), f"Identificador {identificador!r} não existe. "
                         f"Válidos: {', '.join(_por_id())}")


@mcp.resource("fontes://indice")
def indice() -> str:
    """Lista de identificadores disponíveis."""
    return "\n".join(f"{k}: {v.splitlines()[0]}" for k, v in _por_id().items())


def ids_validos() -> set[str]:
    return set(_por_id())


if __name__ == "__main__":
    mcp.run(transport="http", host=os.getenv("MCP_HOST", "127.0.0.1"),
            port=int(os.getenv("MCP_PORT", "8100")))
