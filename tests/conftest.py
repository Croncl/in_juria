"""Testes determinísticos: não chamam modelo, MCP nem jurados (rodam em segundos, sem GPU)."""
import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))


@pytest.fixture(scope="session")
def casos() -> list[dict]:
    return json.loads((RAIZ / "casos.json").read_text(encoding="utf-8"))
