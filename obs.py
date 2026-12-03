"""Observabilidade: log JSON por etapa (sem texto bruto do caso). LangSmith é opcional:
basta definir LANGSMITH_TRACING=true e LANGSMITH_API_KEY no ambiente."""
import hashlib
import json
import os
import time
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

LOG = Path(os.getenv("LOG_DIR", Path(__file__).parent / "logs")) / "etapas.jsonl"
LOG.parent.mkdir(exist_ok=True)
execucao: ContextVar[str] = ContextVar("execucao", default="-")


def digest(texto: str) -> str:
    """Identifica o caso sem guardar o conteúdo."""
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def registrar(etapa: str, **dados):
    linha = {"ts": round(time.time(), 3), "execucao": execucao.get(), "etapa": etapa, **dados}
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(linha, ensure_ascii=False, default=str) + "\n")


@contextmanager
def etapa(nome: str, **dados):
    t0 = time.perf_counter()
    extra: dict = {}
    try:
        yield extra
        registrar(nome, ok=True, dur_s=round(time.perf_counter() - t0, 3), **dados, **extra)
    except Exception as ex:
        registrar(nome, ok=False, dur_s=round(time.perf_counter() - t0, 3),
                  erro=type(ex).__name__, **dados)
        raise
