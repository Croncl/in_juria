"""ÚNICO ponto que conhece o provedor do modelo. Trocar de provedor = mudar LLM_MODEL
(ou modelo_padrao em config/juri.yaml)."""
import asyncio
import os
from contextvars import ContextVar
import tempfile
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
import yaml
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
try:
    import fcntl
except ImportError:      # Windows
    fcntl = None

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
    "openai": {"url": "https://api.openai.com/v1", "env": "OPENAI_API_KEY"},   # pago
    # "auto/...": roteador que escolhe o modelo por conta própria; serve para a demo, não para
    # a avaliação (o modelo que respondeu pode mudar de uma chamada para outra).
    "freeai": {"url": "https://www.freeai.com/api/v1", "env": "FREEAI_API_KEY"},
    # Qualquer outra API compatível com OpenAI, sem mexer no código: "compat:<modelo>" com
    # COMPAT_API_URL (ex.: https://api.together.xyz/v1) e COMPAT_API_KEY no .env.
    "compat": {"url_env": "COMPAT_API_URL", "env": "COMPAT_API_KEY"},
}


# Chaves digitadas na interface: valem só para o julgamento em curso (um ContextVar por
# thread/tarefa), nunca vão para o disco nem para os.environ, que é compartilhado entre os
# visitantes do deploy. Ex.: {"GROQ_API_KEY": "...", "COMPAT_API_URL": "..."}.
# Vazio: vale o .env. Os jurados A2A recebem as mesmas chaves no cabeçalho de cada pedido.
CHAVES_SESSAO: ContextVar[dict] = ContextVar("chaves_sessao", default={})
CABECALHO_CHAVES = "X-Injuria-Chaves"


def _segredo(var: str) -> str:
    return (CHAVES_SESSAO.get().get(var) or os.getenv(var, "")).strip()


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
                 keep_alive=g.get("keep_alive", os.getenv("OLLAMA_KEEP_ALIVE", "30m")))
        if "top_p" in g: p["top_p"] = g["top_p"]
        if "seed" in g: p["seed"] = g["seed"]
    return p


def get_model(nome: str | None = None, geracao: dict | None = None):
    nome = nome or LLM
    provedor, _, modelo = nome.partition(":")
    if provedor in APIS:
        api = APIS[provedor]
        chave = _segredo(api["env"])
        if not chave:
            raise RuntimeError(f"{nome}: informe {api['env']} na barra lateral ou no .env")
        url = api.get("url") or _segredo(api["url_env"])
        if not url:
            raise RuntimeError(f"{nome}: informe {api['url_env']} na barra lateral ou no .env")
        extra = {"extra_body": api["extra_body"]} if api.get("extra_body") else {}
        return init_chat_model(modelo, model_provider="openai", base_url=url, api_key=chave,
                               max_retries=int(os.getenv("API_RETRIES", "8")), timeout=180,
                               **extra, **_params(nome, geracao))
    return init_chat_model(nome, **_params(nome, geracao))


def descarregar(nome: str | None) -> None:
    """Tira um modelo do Ollama da memória agora (keep_alive=0). Usado para o juiz-presidente
    (gemma4:12b) e os jurados (qwen3.5:4b) não ocuparem a memória ao mesmo tempo: a iGPU
    divide a RAM com o sistema. Em provedores de API não faz nada."""
    if not nome or not nome.startswith("ollama:"):
        return
    import requests
    url = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    url = url if url.startswith("http") else f"http://{url}"
    try:
        requests.post(f"{url}/api/generate", json={"model": nome.partition(":")[2], "keep_alive": 0},
                      timeout=30)
    except requests.RequestException:
        pass        # só economia de memória: se falhar, o Ollama troca sozinho quando faltar


def estruturado(modelo, esquema, nome: str | None = None):
    """Saída estruturada com o método que o provedor aceita (json_schema por padrão)."""
    metodo = APIS.get((nome or LLM).partition(":")[0], {}).get("estruturado", "json_schema")
    return modelo.with_structured_output(esquema, method=metodo, include_raw=True)


# ---------------------------------------------------------------- cota das APIs gratuitas
# Cenário B (11/12/2026): 3 jurados Gemma em paralelo no Gemini -> 16 de 30 chamadas com 429
# (cota por minuto), e o jurado que falha sai da contagem. Duas defesas:
#  1. SERIAL_PROVEDORES: uma chamada por vez a esses provedores, ENTRE processos (cada jurado
#     é um processo), com uma trava de arquivo. Padrão: gemini e groq (cota gratuita do Groq:
#     8 mil tokens/min por modelo; uma chamada de jurado tem ~3,5 mil).
#  2. Em 429, espera ESPERA_429 s (crescente) e tenta de novo o MESMO modelo. O retry do
#     cliente OpenAI espera poucos segundos; a janela de cota do Gemini é de 1 minuto.
SERIAL = {p.strip() for p in os.getenv("SERIAL_PROVEDORES", "gemini,groq").split(",") if p.strip()}
ESPERA_429 = float(os.getenv("ESPERA_429", "30"))
TENTATIVAS_429 = int(os.getenv("TENTATIVAS_429", "4"))


def _cota(ex: Exception) -> bool:
    return getattr(ex, "status_code", None) == 429 or "RateLimit" in type(ex).__name__


@asynccontextmanager
async def _vez(nome: str | None):
    provedor = (nome or LLM).partition(":")[0]
    if provedor not in SERIAL or fcntl is None:   # fcntl não existe no Windows: sem trava
        yield
        return
    with open(Path(tempfile.gettempdir()) / f"injuria-{provedor}.lock", "w") as f:
        await asyncio.to_thread(fcntl.flock, f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


async def invocar(modelo, msgs, nome: str | None = None):
    """ainvoke com trava por provedor e espera longa em 429 (o modelo nunca é trocado)."""
    for i in range(TENTATIVAS_429 + 1):
        try:
            async with _vez(nome):
                return await modelo.ainvoke(msgs)
        except Exception as ex:
            if not _cota(ex) or i == TENTATIVAS_429:
                raise
        await asyncio.sleep(ESPERA_429 * (i + 1))   # fora da trava: outros jurados seguem


def get_judge():
    return get_model(JUIZ)


def get_embeddings():
    return init_embeddings(EMB)
