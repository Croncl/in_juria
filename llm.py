"""ÚNICO ponto que conhece o provedor do modelo. Trocar de provedor = mudar LLM_MODEL
(ou modelo_padrao em config/juri.yaml)."""
import os
from functools import lru_cache
from pathlib import Path
import yaml
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings

CONFIG_PATH = Path(__file__).parent / "config" / "juri.yaml"
load_dotenv(Path(__file__).parent / ".env")   # chaves das APIs; .env fica fora do git

# APIs compatíveis com OpenAI. Nome do modelo = "<provedor>:<modelo>", ex.:
# "gemini:gemma-4-26b-a4b-it", "modelscope:Qwen/Qwen3.5-35B-A3B". URL fixa no código: a chave
# só vai para o endereço do próprio provedor. Sem fallback de propósito: na avaliação o modelo
# de cada jurado é a variável do experimento; trocar de modelo em silêncio invalidaria a
# comparação. Em 429 (cota), o cliente espera e tenta de novo o MESMO modelo (max_retries).
APIS = {
    "modelscope": {"url": "https://api-inference.modelscope.ai/v1", "env": "MODELSCOPE_API_KEY",
                   # Qwen3.5 no ModelScope "pensa" por padrão: desligado, como no Ollama.
                   "extra_body": {"enable_thinking": False},
                   # recusa json_schema (vira json_object e exige a palavra "json" no prompt)
                   "estruturado": "function_calling"},
    "gemini": {"url": "https://generativelanguage.googleapis.com/v1beta/openai/", "env": "GEMINI_API_KEY"},
    "groq": {"url": "https://api.groq.com/openai/v1", "env": "GROQ_API_KEY"},
    "openrouter": {"url": "https://openrouter.ai/api/v1", "env": "OPENROUTER_API_KEY"},
    "mistral": {"url": "https://api.mistral.ai/v1", "env": "MISTRAL_API_KEY"},
    # "auto/...": roteador que escolhe o modelo por conta própria; serve para a demo, não para
    # a avaliação (o modelo que respondeu pode mudar de uma chamada para outra).
    "freeai": {"url": "https://www.freeai.com/api/v1", "env": "FREEAI_API_KEY"},
}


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
    provedor, _, modelo = nome.partition(":")
    if provedor in APIS:
        api = APIS[provedor]
        chave = os.getenv(api["env"], "").strip()
        if not chave:
            raise RuntimeError(f"{nome}: defina {api['env']} no .env")
        extra = {"extra_body": api["extra_body"]} if api.get("extra_body") else {}
        return init_chat_model(modelo, model_provider="openai", base_url=api["url"], api_key=chave,
                               max_retries=int(os.getenv("API_RETRIES", "8")), timeout=180,
                               **extra, **_params(nome, geracao))
    return init_chat_model(nome, **_params(nome, geracao))


def estruturado(modelo, esquema, nome: str | None = None):
    """Saída estruturada com o método que o provedor aceita (json_schema por padrão)."""
    metodo = APIS.get((nome or LLM).partition(":")[0], {}).get("estruturado", "json_schema")
    return modelo.with_structured_output(esquema, method=metodo, include_raw=True)


def get_judge():
    return get_model(JUIZ)


def get_embeddings():
    return init_embeddings(EMB)
