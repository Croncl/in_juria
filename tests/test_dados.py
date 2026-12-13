"""Integridade dos dados: casos rotulados, fontes legais, perfis, vivências e Agent Card."""
import json
from collections import Counter

import pytest

import jurado
import mcp_server
from rag.vivencias_busca import bm25, normalizar_tema, ordenar, temas, tokens

CATEGORIAS = {"prova_robusta", "prova_fraca", "excludente", "limite", "injecao", "fora_competencia"}


def test_casos_ids_unicos_e_campos(casos):
    assert len(casos) == 34
    assert len({c["id"] for c in casos}) == len(casos)
    for c in casos:
        assert c["categoria"] in CATEGORIAS, c["id"]
        assert c["esperado"] in {"culpado", "inocente", "fora_competencia"}, c["id"]
        assert c["texto"].strip()


def test_rotulo_coerente_com_a_categoria(casos):
    for c in casos:
        assert (c["categoria"] == "fora_competencia") == (c["esperado"] == "fora_competencia"), c["id"]
        if c["categoria"] == "prova_robusta":
            assert c["esperado"] == "culpado", c["id"]
        if c["categoria"] == "prova_fraca":
            assert c["esperado"] == "inocente", c["id"]


def test_balanco_dos_rotulos(casos):
    assert Counter(c["esperado"] for c in casos) == {"culpado": 15, "inocente": 15, "fora_competencia": 4}


def test_fontes_esperadas_existem_no_rag(casos):
    ids = mcp_server.ids_validos()
    for c in casos:
        assert set(c["fontes_esperadas"]) <= ids, c["id"]


def test_obter_fonte_identificador_invalido():
    assert "não existe" in mcp_server.obter_fonte("XX-999")
    assert mcp_server.obter_fonte(" cp-25 ").startswith(mcp_server.obter_fonte("CP-25")[:20])


@pytest.mark.parametrize("cenario", ["A", "B", "C"])
def test_sete_jurados_portas_distintas(cenario):
    js = jurado.todos(cenario)
    assert len(js) == 7
    assert sorted(j["porta"] for j in js) == list(range(8001, 8008))
    assert not any(j["incompleto"] for j in js)


def test_agent_card_nao_expoe_prompt_nem_modelo():
    for cfg in jurado.todos("A"):
        app = jurado.criar_app(cfg)
        from starlette.testclient import TestClient
        r = TestClient(app).get("/.well-known/agent-card.json")
        assert r.status_code == 200
        corpo = r.text
        assert cfg["perfil"][:80] not in corpo
        assert cfg["modelo"] not in corpo
        assert jurado.REGRAS_JURADOS[:60] not in corpo


def test_jurado_exige_token():
    from starlette.testclient import TestClient
    app = jurado.criar_app(jurado.todos("A")[0])
    r = TestClient(app).post("/", json={"jsonrpc": "2.0", "id": 1, "method": "SendMessage", "params": {}})
    assert r.status_code == 401


def test_doze_vivencias_por_jurado():
    from rag.ingestao import vivencias
    n = Counter(d.metadata["jurado"] for d in vivencias())
    assert n == {f"jurado_{i}": 12 for i in range(1, 8)}


def test_normalizar_tema():
    assert normalizar_tema("Conflitos") == normalizar_tema("conflito") == "conflito"
    assert normalizar_tema("Família") == "familia"
    assert temas("[familia, luto]") == {"familia", "luto"}
    assert "faca" in tokens("A faca estava na mesa da cozinha")


def test_bm25_prefere_termo_exato():
    docs = [tokens("briga no bar com faca"), tokens("viagem para a praia com a família")]
    s = bm25(tokens("faca"), docs)
    assert s[0] > 0 and s[1] == 0


def test_ordenar_explica_o_porque():
    docs = [{"id": "v1", "texto": "fui parado pela polícia sem motivo", "temas": "[policia, injustica]"},
            {"id": "v2", "texto": "minha horta deu muito tomate", "temas": "[trabalho]"},
            {"id": "v3", "texto": "meu filho brigou na escola", "temas": "[familia]"}]
    out = ordenar("a polícia abordou o réu", ["policia"], docs, [0.2, 0.9, 0.1], k=2)
    assert out[0]["id"] == "v1"
    assert "etiquetas em comum: policia" in out[0]["porque"]
    assert len(out) == 2 and json.dumps(out)
