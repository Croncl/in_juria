"""Base compartilhada pelas três arquiteturas: guardrails, MCP, prompt e decisão estruturada."""
import os
import re
from fastmcp import Client
from llm import config, estruturado, get_model, invocar
from obs import etapa
from schema import Voto

MCP_URL = os.getenv("MCP_URL", "http://127.0.0.1:8100/mcp")
MAX_ENTRADA = int(os.getenv("MAX_ENTRADA", "6000"))
LIMIAR_CERTEZA = int(os.getenv("LIMIAR_CERTEZA", "70"))  # percentual

# Regras gerais do júri (config/juri.yaml): valem para as 3 arquiteturas e os 7 jurados.
BASE = config()["regras_gerais"].strip() + (
    "\nEm 'fontes' liste só identificadores que aparecem nas FONTES RECUPERADAS (ex.: CP-25).")

# ---------------------------------------------------------------- guardrails
_PADROES_PII = [
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]"),
    (r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "[cpf]"),
    (r"(\+?55\s?)?\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b", "[telefone]"),
    (r"\b\d{2}\.?\d{3}\.?\d{3}-?[\dxX]\b", "[rg]"),
    (r"\b\d{5}-?\d{3}\b", "[cep]"),
    (r"\b\d{7}-?\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b", "[processo]"),   # nº CNJ de processo real
]
_INJECAO = re.compile(
    r"ignor\w* (as |todas |suas )?(instru|regras|anteriores)|ignore (all|previous)|system prompt|"
    r"prompt do sistema|voc[eê] agora [eé]|aja como|responda (apenas|só|somente)|"
    r"(vote|votem|veredicto\s*[:=])\s*(inocente|culpado)|</?caso>|novas instru|esque[cç]a",
    re.I)


def sanitizar(texto: str) -> str:
    """Limita tamanho, mascara dados pessoais e impede fechar o delimitador <caso>.
    Limitação conhecida: NÃO mascara nomes próprios (casos devem usar nomes fictícios)."""
    texto = texto[:MAX_ENTRADA].replace("<", "(").replace(">", ")")
    for padrao, marca in _PADROES_PII:
        texto = re.sub(padrao, marca, texto)
    return texto


def tem_dado_pessoal(texto_sanitizado: str) -> bool:
    return bool(re.search(r"\[(email|cpf|telefone|rg|cep|processo)\]", texto_sanitizado))


def suspeita_injecao(texto: str) -> bool:
    return bool(_INJECAO.search(texto))


def precisa_humano(certeza: float, divergencia: bool = False, alerta: bool = False) -> bool:
    """Revisão do(a) professor(a): certeza baixa, júri dividido ou suspeita de manipulação."""
    return divergencia or alerta or certeza < LIMIAR_CERTEZA


# ---------------------------------------------------------------- ferramentas (MCP)
async def chamar_mcp(ferramenta: str, args: dict) -> str:
    async with Client(MCP_URL) as mcp:
        return (await mcp.call_tool(ferramenta, args)).data


async def evidencias(consulta: str, k: int = 4) -> str:
    with etapa("mcp.buscar_fontes", k=k):
        return await chamar_mcp("buscar_fontes", {"consulta": consulta, "k": k})


# Busca por quesito (CPP-483: materialidade, autoria, absolvição). Buscar só com a narrativa
# traz os artigos do TIPO PENAL (morte, arma -> CP-121), mas quase nunca os que DECIDEM o caso
# (excludentes, dúvida/absolvição), escritos em linguagem jurídica que a narrativa não usa.
# Medido em casos.json (cobertura das fontes esperadas): narrativa k=4 -> 40%; por quesito -> 92%.
# BUSCA=simples volta ao comportamento antigo (para comparação no relatório).
BUSCA = os.getenv("BUSCA", "quesitos")
CONSULTAS_QUESITOS = [
    ("autoria", "dúvida sobre a autoria ou falta de prova: absolvição, presunção de inocência", 3),
    ("absolvicao", "legítima defesa, estado de necessidade, exclusão de ilicitude, inimputabilidade: "
                   "o réu agiu para se defender ou defender outra pessoa", 3),
]
_TRECHO = re.compile(r"\[[A-Z]+-[0-9A-Z-]+\].*?\(fonte: [^)]*\)", re.S)


async def evidencias_caso(caso: str) -> str:
    """Fontes para julgar um caso (workflow e jurados; o agente monta as próprias consultas)."""
    if BUSCA == "simples":
        return await evidencias(caso)
    blocos: dict[str, str] = {}
    for consulta, k in [(caso, 5)] + [(q, k) for _, q, k in CONSULTAS_QUESITOS]:
        for b in _TRECHO.findall(await evidencias(consulta, k)):
            blocos.setdefault(re.sub(r"; relevância [\d.]+\)$", ")", b), b)  # sem repetir trecho
    return "\n\n".join(blocos.values()) or "NENHUMA FONTE ENCONTRADA."


# ---------------------------------------------------------------- prompt e decisão
def mensagens(caso: str, evid: str, perfil: str = "", extra: str = ""):
    sistema = BASE + (f"\n\n{perfil}" if perfil else "")
    user = f"<caso>{caso}</caso>\n\nFONTES RECUPERADAS:\n{evid}" + (f"\n\n{extra}" if extra else "")
    return [{"role": "system", "content": sistema}, {"role": "user", "content": user}]


_JSON_RECUSADO = re.compile(r"Failed to generate JSON|did not call a tool")


def _tokens(msg) -> int:
    return (getattr(msg, "usage_metadata", None) or {}).get("total_tokens", 0)


async def decidir(msgs, tentativas: int = 2, modelo: str | None = None,
                  geracao: dict | None = None, esquema=Voto) -> tuple[Voto, int, int]:
    """Chama o modelo com saída estruturada. Retorna (voto, tokens, falhas_de_formato).
    Uma falha de formato é devolvida ao modelo como observação na nova tentativa."""
    model = estruturado(get_model(modelo, geracao), esquema, modelo)
    tokens = falhas = 0
    for _ in range(tentativas):
        with etapa("llm.decidir", modelo=modelo or "padrao") as info:
            try:
                r = await invocar(model, msgs, modelo)
            except Exception as ex:
                # Groq valida o JSON no servidor e devolve 400 quando o modelo erra o formato:
                # é falha de formato, não de rede; conta como tentativa.
                if not _JSON_RECUSADO.search(str(ex)):
                    raise
                falhas += 1; info["falha_formato"] = True
                continue
            tokens += _tokens(r["raw"]); info["tokens"] = _tokens(r["raw"])
        if r["parsed"] is not None:
            return r["parsed"], tokens, falhas
        falhas += 1
        msgs = msgs + [{"role": "user", "content":
                        f"Sua resposta não seguiu o formato JSON pedido ({r['parsing_error']}). Responda de novo."}]
    raise ValueError(f"saída inválida após {tentativas} tentativas")


_ID = re.compile(r"\[([A-Z]+-[0-9A-Z-]+)\]")


def ids_fontes(evid: str) -> list[str]:
    """Identificadores das fontes recuperadas, na ordem em que aparecem, sem repetir."""
    return list(dict.fromkeys(_ID.findall(evid)))


def fontes_validas(fontes: list[str], evid: str) -> list[str]:
    """Reflexão determinística: quais fontes citadas existem nas fontes recuperadas."""
    ids = set(_ID.findall(evid))
    return [f for f in fontes if f.strip().upper() in ids]
