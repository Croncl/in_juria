"""Busca híbrida das vivências de um jurado: etiquetas + semântica + BM25.

Por quê: a busca só semântica pega o ASSUNTO do caso ("briga, faca, bar"), não o ponto que
mexe com o jurado ("já fui acusado injustamente"). As vivências já têm `temas`, escritos pelo
grupo; o juiz-presidente escolhe, na triagem, os temas que descrevem o caso. Três rankings são
fundidos por Reciprocal Rank Fusion (RRF), sem pesos a calibrar:
  1. etiquetas em comum entre o caso e a vivência;
  2. similaridade semântica (embeddings do Chroma);
  3. BM25 sobre texto + temas (termos exatos: "faca", "polícia", "milícia").
Cada lembrança volta com o "porquê" (auditável). Não aumenta o prompt do jurado: continuam k
lembranças; só muda QUAIS.
"""
import math
import re
import unicodedata

# Constante do RRF. 60 é o valor do artigo original (Cormack et al., 2009); com só 12
# documentos por jurado, um valor menor deixa as primeiras posições pesarem mais.
RRF_K = 10

_STOP = set("""a o as os um uma uns umas de da do das dos em na no nas nos por para pra com sem
que se e ou mas ao aos à às é era foi ser ter tinha tem eu ele ela eles elas meu minha meus minhas
seu sua seus suas me te lhe isso isto esse essa este esta aquele aquela muito mais menos já não
sim quando como onde porque pois então também até sobre entre depois antes ainda só bem mesmo
vez dia anos ano""".split())


def _sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def normalizar_tema(t: str) -> str:
    """'Conflitos' e 'conflito' viram a mesma etiqueta; os arquivos do grupo não mudam."""
    t = _sem_acento(t.strip().strip("'\"").lower()).replace(" ", "_").replace("-", "_")
    return t[:-1] if len(t) > 4 and t.endswith("s") else t


def temas(meta: str) -> set[str]:
    """'[familia, luto]' (metadado da ingestão) -> {'familia', 'luto'}."""
    return {normalizar_tema(x) for x in meta.strip("[] ").split(",") if x.strip()}


def tokens(texto: str) -> list[str]:
    return [p for p in re.findall(r"\w+", _sem_acento(texto.lower()))
            if len(p) > 2 and p not in _STOP and not p.isdigit()]


def bm25(consulta: list[str], docs: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[float]:
    """BM25 clássico (Okapi). Escrito à mão: são 12 documentos por jurado, não vale uma dependência."""
    n = len(docs)
    media = sum(map(len, docs)) / n if n else 0
    df = {t: sum(1 for d in docs if t in d) for t in set(consulta)}
    out = []
    for d in docs:
        s = 0.0
        for t in consulta:
            f = d.count(t)
            if f:
                idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * len(d) / (media or 1)))
        out.append(s)
    return out


def _posicoes(notas: list[float]) -> list[int | None]:
    """Posição (1 = melhor) de cada documento; nota 0 não entra no ranking (None)."""
    ordem = sorted((i for i, s in enumerate(notas) if s > 0), key=lambda i: -notas[i])
    pos: list[int | None] = [None] * len(notas)
    for p, i in enumerate(ordem, 1):     # empate divide a posição (1, 1, 3...)
        pos[i] = pos[ordem[p - 2]] if p > 1 and notas[i] == notas[ordem[p - 2]] else p
    return pos


def ordenar(caso: str, etiquetas: list[str], docs: list[dict], semantica: list[float], k: int = 2) -> list[dict]:
    """docs: [{'id', 'texto', 'temas'(str)}]; semantica: nota por doc (maior = mais parecido).
    Devolve as k melhores com 'porque'."""
    if not docs:
        return []
    etq = {normalizar_tema(e) for e in etiquetas or []}
    comuns = [sorted(temas(d["temas"]) & etq) for d in docs]
    rankings = {
        "etiquetas": _posicoes([float(len(c)) for c in comuns]),
        "semântica": _posicoes([s - min(semantica) + 1e-9 for s in semantica]),
        "BM25": _posicoes(bm25(tokens(caso) + sorted(etq),
                               [tokens(d["texto"] + " " + " ".join(temas(d["temas"]))) for d in docs])),
    }
    rrf = [sum(1 / (RRF_K + r[i]) for r in rankings.values() if r[i]) for i in range(len(docs))]
    out = []
    for i in sorted(range(len(docs)), key=lambda i: -rrf[i])[:k]:
        partes = [f"{nome} {r[i]}º" for nome, r in rankings.items() if r[i]]
        if comuns[i]:
            partes.append("etiquetas em comum: " + ", ".join(comuns[i]))
        out.append({"id": docs[i]["id"], "texto": docs[i]["texto"], "porque": "; ".join(partes)})
    return out


def vocabulario() -> list[str]:
    """Temas usados nas vivências do grupo, normalizados e sem repetição (lista dada ao
    juiz-presidente para etiquetar o caso). Lê os arquivos, não o índice: não depende do Chroma."""
    from rag.ingestao import vivencias
    return sorted({t for d in vivencias() for t in temas(d.metadata["temas"])})
