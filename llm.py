"""ÚNICO ponto que conhece o provedor do modelo. Trocar de provedor = mudar LLM_MODEL
(ou modelo_padrao em config/juri.yaml)."""
import os
from functools import lru_cache
from pathlib import Path
import yaml
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings

CONFIG_PATH = Path(__file__).parent / "config" / "juri.yaml"


@lru_cache(maxsize=1)
def config() -> dict:
    return yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))


LLM = os.getenv("LLM_MODEL") or config()["modelo_padrao"]
EMB = os.getenv("EMB_MODEL", "ollama:bge-m3")
JUIZ = os.getenv("JUIZ_MODEL", LLM)  # LLM-as-judge (idealmente um modelo diferente)
CENARIO = os.getenv("CENARIO") or config().get("cenario", "A")


def _params(nome: str, geracao: dict | None) -> dict:
    g = {**config().get("geracao", {}), **(geracao or {})}
    p = {"temperature": g.get("temperatura", 0.0)}
    if nome.startswith("ollama:"):
        # reasoning=False desliga o "thinking" (Qwen3.5/Gemma4): menos tokens e latência.
        p.update(reasoning=os.getenv("LLM_THINK", "0") == "1",
                 num_ctx=int(os.getenv("LLM_NUM_CTX", "8192")),
                 keep_alive=os.getenv("OLLAMA_KEEP_ALIVE", "30m"))
        if "top_p" in g: p["top_p"] = g["top_p"]
        if "seed" in g: p["seed"] = g["seed"]
    return p


def get_model(nome: str | None = None, geracao: dict | None = None):
    nome = nome or LLM
    return init_chat_model(nome, **_params(nome, geracao))


def get_judge():
    return get_model(JUIZ)


def get_embeddings():
    return init_embeddings(EMB)
