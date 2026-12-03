"""Ingestão do RAG: lê rag/docs/*.md, quebra em chunks por regra/artigo e indexa no Chroma.

Chunking: cada seção "## <ID> - <título>" vira um chunk (unidade natural de citação).
Seções longas são subdivididas por parágrafo mantendo o mesmo ID, para a citação não se perder.
Uso: python -m rag.ingestao   (recriar sempre que mudar EMB_MODEL ou os documentos)
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from langchain_chroma import Chroma  # noqa: E402
from langchain_core.documents import Document  # noqa: E402
from llm import EMB, get_embeddings  # noqa: E402

DOCS = Path(__file__).parent / "docs"
INDICE = Path(__file__).parent / "indice"
COLECAO = "fontes"
MAX_CHARS = 1200


def chunks(arquivo: Path) -> list[Document]:
    texto = arquivo.read_text(encoding="utf-8")
    fonte_doc = texto.splitlines()[0].lstrip("# ").strip()
    out = []
    for secao in re.split(r"^## ", texto, flags=re.M)[1:]:
        titulo, _, corpo = secao.partition("\n")
        rid = titulo.split(" - ")[0].strip()
        partes, atual = [], ""
        for par in corpo.strip().split("\n"):
            if len(atual) + len(par) > MAX_CHARS and atual:
                partes.append(atual); atual = ""
            atual += par + "\n"
        partes.append(atual)
        for i, p in enumerate(partes):
            out.append(Document(page_content=f"[{rid}] {titulo.strip()}\n{p.strip()}",
                                metadata={"id": rid, "titulo": titulo.strip(), "parte": i,
                                          "documento": fonte_doc, "arquivo": arquivo.name}))
    return out


def todos_chunks() -> list[Document]:
    return [d for arq in sorted(DOCS.glob("*.md")) for d in chunks(arq)]


def construir():
    shutil.rmtree(INDICE, ignore_errors=True)
    docs = todos_chunks()
    Chroma.from_documents(docs, get_embeddings(), collection_name=COLECAO,
                          persist_directory=str(INDICE),
                          ids=[f"{d.metadata['id']}#{d.metadata['parte']}" for d in docs],
                          collection_metadata={"embedding": EMB})
    print(f"{len(docs)} chunks indexados em {INDICE} com {EMB}")


if __name__ == "__main__":
    construir()
