"""Interface do IN-JÚR-IA (Streamlit): julgar um caso ao vivo e conhecer os jurados.

Uso: streamlit run app.py
A barra lateral sobe/para o servidor MCP (porta 8100) e os 7 jurados A2A (8001-8007).
Só para casos HIPOTÉTICOS: o texto é enviado ao modelo escolhido (local ou API)."""
import asyncio
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import streamlit as st
import yaml

RAIZ = Path(__file__).parent
LOGS = RAIZ / "logs"
st.set_page_config(page_title="IN-JÚR-IA", page_icon="⚖️", layout="wide")

import agente        # noqa: E402  (depois do set_page_config)
import comum         # noqa: E402
import llm           # noqa: E402
import multiagente   # noqa: E402
import workflow      # noqa: E402

JUIZ_FIXO = multiagente.JUIZ_PRESIDENTE_MODEL     # modelo fixo do juiz-presidente (YAML ou .env)
MODELOS = ["modelscope:Qwen/Qwen4-35B-A3B", "ollama:gpt-oss:20b", "ollama:qwen3.5:4b",
           "ollama:gemma4:12b", "groq:openai/gpt-oss-20b", "gemini:gemma-4-26b-a4b-it",
           "openai:gpt-5-mini"]
PORTA_MCP = 8100
COR = {"culpado": "red", "inocente": "green", "fora_competencia": "gray"}
ICONE = {"culpado": "⚖️", "inocente": "🕊️", "fora_competencia": "↩️"}


# ================================================================ dados (fichas, casos)
def _md(caminho: Path) -> tuple[dict, str]:
    _, front, corpo = caminho.read_text(encoding="utf-8").split("---", 2)
    return yaml.safe_load(front) or {}, corpo.strip()


def _campo(texto: str, nome: str) -> str:
    m = re.search(rf"^- {nome}:\s*(.+)$", texto, re.M)
    return m.group(1).strip() if m else ""


def _vivencias(nome: str) -> list[dict]:
    arq = RAIZ / "perfis" / "vivencias" / f"{nome}.md"
    if not arq.exists():
        return []
    out = []
    for bloco in re.split(r"^### ", arq.read_text(encoding="utf-8"), flags=re.M)[1:]:
        cab, _, resto = bloco.partition("\n")
        meta = dict(re.findall(r"^- (\w+):\s*(.+)$", resto, re.M))
        texto = "\n".join(l for l in resto.splitlines() if l.strip() and not l.startswith("- ")).strip()
        out.append({"id": cab.strip(), "texto": texto, **meta})
    return out


@st.cache_data
def fichas() -> dict[str, dict]:
    """jurado_N -> perfil humano, skill, traços, vivências e modelos por cenário."""
    out = {}
    for arq in sorted((RAIZ / "perfis").glob("jurado_*.md")):
        meta, corpo = _md(arq)
        sk_meta, sk_corpo = _md(RAIZ / "skills" / meta["skill"] / "SKILL.md")
        m = re.search(r"```yaml\n(.*?)```", sk_corpo, re.S)
        tracos = (yaml.safe_load(m.group(1)) or {}).get("tracos", {}) if m else {}
        perfil = corpo.split("## D.")[0].replace("## B. Perfil humano", "").strip()
        out[arq.stem] = {
            "nome": _campo(corpo, "Nome fictício") or arq.stem, "idade": _campo(corpo, "Idade"),
            "profissao": _campo(corpo, "Profissão"), "origem": _campo(corpo, "Origem / contexto social"),
            "porta": meta.get("porta"), "card": meta.get("card", {}), "modelos": meta.get("modelos") or {},
            "perfil": perfil, "skill": sk_meta, "skill_corpo": re.sub(r"```yaml.*?```", "", sk_corpo, flags=re.S),
            "tracos": tracos, "vivencias": _vivencias(arq.stem)}
    return out


@st.cache_data
def casos() -> list[dict]:
    return json.loads((RAIZ / "casos.json").read_text(encoding="utf-8"))


def _por_porta(i: int) -> tuple[str, dict]:
    """i-ésimo jurado convocado (portas 8001.. -> jurado_1..)."""
    nome = f"jurado_{i + 1}"
    return nome, fichas().get(nome, {"nome": nome, "profissao": ""})


# ================================================================ serviços (MCP e jurados)
def porta_aberta(porta: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", porta)) == 0


@st.cache_resource
def processos() -> dict:
    """Processos abertos por ESTA interface (sobrevivem aos reruns do Streamlit)."""
    return {"mcp": None, "jurados": [], "config": None}


def _abrir(args: list[str], env: dict, log: str) -> subprocess.Popen:
    LOGS.mkdir(exist_ok=True)
    return subprocess.Popen([sys.executable, *args], cwd=RAIZ, env={**os.environ, **env},
                            stdout=open(LOGS / log, "a"), stderr=subprocess.STDOUT)


def subir_mcp():
    processos()["mcp"] = _abrir(["mcp_server.py"], {}, "app_mcp.log")


def subir_jurados(cenario: str, modelo: str):
    p = processos()
    for nome in fichas():
        p["jurados"].append(_abrir(["jurado.py"], {"JURADO": nome, "CENARIO": cenario, "LLM_MODEL": modelo},
                                   f"app_{nome}.log"))
    p["config"] = {"cenario": cenario, "modelo": modelo}


def parar_jurados():
    p = processos()
    for proc in p["jurados"]:
        proc.terminate()
    for proc in p["jurados"]:
        try:
            proc.wait(10)          # libera as portas antes de um novo "subir"
        except subprocess.TimeoutExpired:
            proc.kill()
    p["jurados"], p["config"] = [], None


def esperar(portas: list[int], segundos: int = 40) -> bool:
    fim = time.time() + segundos
    while time.time() < fim:
        if all(porta_aberta(x) for x in portas):
            return True
        time.sleep(0.5)
    return False


def modelo_do_jurado(nome: str, cenario: str, modelo_a: str) -> str:
    return (fichas()[nome]["modelos"] or {}).get(cenario) or modelo_a


# ================================================================ barra lateral
def chaves_da_sessao(sb, modelo: str) -> dict:
    """Chave da API digitada na interface. Fica só em st.session_state (memória desta aba do
    navegador): não vai para o .env, o disco, os logs nem os.environ (compartilhado entre os
    visitantes do deploy). Vale para workflow, agente, juiz-presidente e, no cabeçalho de cada
    pedido A2A, para os jurados. Sem ela, vale a chave do .env, se houver."""
    api = llm.APIS.get(modelo.partition(":")[0])
    if not api:
        return {}
    guardadas = st.session_state.setdefault("chaves_api", {})
    no_env = bool(os.getenv(api["env"], "").strip())
    digitada = sb.text_input(f"Chave da API ({api['env']})", value=guardadas.get(api["env"], ""),
                             type="password", placeholder="usando a do servidor" if no_env else "cole aqui",
                             help="Fica só nesta aba do navegador, enquanto ela estiver aberta. "
                                  "Não é salva no projeto nem em disco.")
    sb.caption("🔒 A chave não é salva: fica só nesta aba do navegador e some ao fechá-la.")
    guardadas[api["env"]] = digitada.strip()
    if api.get("url_env"):
        guardadas[api["url_env"]] = sb.text_input(
            f"URL da API ({api['url_env']})", value=guardadas.get(api["url_env"], ""),
            placeholder="https://.../v1").strip()
    if not guardadas[api["env"]] and not no_env:
        sb.warning("Informe a chave da API para usar este modelo.")
    return {k: v for k, v in guardadas.items() if v}


def barra_lateral() -> dict:
    sb = st.sidebar
    sb.title("⚖️ IN-JÚR-IA")
    sb.caption("Tribunal do júri simulado com agentes de IA. **Só casos hipotéticos.**")

    sb.subheader("Modelo")
    padrao = os.getenv("LLM_MODEL") or llm.config()["modelo_padrao"]     # o do .env vem selecionado
    opcoes = MODELOS if padrao in MODELOS else [padrao, *MODELOS]
    modelo = sb.selectbox("Juiz-presidente, workflow e agente (e os 7 jurados no cenário A)",
                          opcoes, index=opcoes.index(padrao), accept_new_options=True,
                          help="formato provedor:modelo (ex.: groq:openai/gpt-oss-20b); digite outro "
                               "se quiser. Provedores: " + ", ".join(["ollama", *llm.APIS]))
    chaves = chaves_da_sessao(sb, modelo)
    llm.LLM = modelo                      # get_model() lê llm.LLM a cada chamada
    local = modelo.startswith("ollama:")
    if JUIZ_FIXO and JUIZ_FIXO != modelo:
        mesmo = sb.toggle("Juiz-presidente neste mesmo modelo", value=not local,
                          help=f"Desligado: o juiz-presidente usa `{JUIZ_FIXO}` (config/juri.yaml ou "
                               "JUIZ_PRESIDENTE_MODEL). Ligue se esse modelo não estiver disponível.")
        multiagente.JUIZ_PRESIDENTE_MODEL = None if mesmo else JUIZ_FIXO
    paralelo = sb.toggle("Jurados em paralelo", value=not local,
                         help="Por API, os 7 votam ao mesmo tempo. Com um modelo local, em série (uma GPU).")
    multiagente.PARALELO = paralelo

    sb.subheader("Serviços")
    mcp_ok = porta_aberta(PORTA_MCP)
    c1, c2 = sb.columns([3, 2])
    c1.markdown(f"{'🟢' if mcp_ok else '🔴'} **MCP** (fontes e vivências)")
    if not mcp_ok and c2.button("Subir", key="mcp"):
        subir_mcp()
        with sb.spinner("subindo o MCP…"):
            esperar([PORTA_MCP], 60)
        st.rerun()

    portas = [f["porta"] for f in fichas().values()]
    no_ar = sum(porta_aberta(x) for x in portas)
    cfg = processos()["config"]
    # cenário A: os jurados usam o modelo com que subiram; trocar o modelo na barra não os muda
    divergente = bool(cfg and cfg["cenario"] == "A" and cfg["modelo"] != modelo)
    sb.markdown(f"{'🟢' if no_ar == 7 else '🟡' if no_ar else '🔴'} **Jurados A2A**: {no_ar}/7 no ar")
    if cfg:
        sb.caption(f"subidos aqui: cenário {cfg['cenario']}, modelo `{cfg['modelo']}`")
        if divergente:
            sb.error(f"Os jurados rodam com `{cfg['modelo']}`, não com o modelo escolhido. "
                     "O júri fica bloqueado até reiniciá-los.")
            if sb.button("🔄 Reiniciar jurados com este modelo", width="stretch"):
                parar_jurados()
                subir_jurados("A", modelo)
                with sb.spinner("reiniciando os 7 jurados…"):
                    esperar(portas)
                st.rerun()
    elif no_ar:
        sb.caption("subidos fora desta interface (cenário e modelo desconhecidos)")
    cenario = sb.radio("Cenário dos jurados", ["A", "B", "C"], horizontal=True,
                       help="A: os 7 com o modelo acima. B e C: modelo de cada ficha (perfis/jurado_N.md).")
    c1, c2 = sb.columns(2)
    if c1.button("Subir jurados", disabled=no_ar == 7, width="stretch"):
        subir_jurados(cenario, modelo)
        with sb.spinner("subindo os 7 jurados…"):
            esperar(portas)
        st.rerun()
    if c2.button("Parar", disabled=not processos()["jurados"], width="stretch"):
        parar_jurados()
        time.sleep(1)
        st.rerun()
    with sb:
        andamento_lateral()
    return {"modelo": modelo, "chaves": chaves, "mcp": mcp_ok, "jurados": no_ar, "divergente": divergente,
            "cenario": (cfg or {}).get("cenario", cenario)}


# ================================================================ peças visuais
def selo(veredicto: str) -> str:
    return f":{COR.get(veredicto, 'gray')}-badge[{ICONE.get(veredicto, '')} {veredicto.upper()}]"


def certeza(valor) -> None:
    v = int(valor or 0)
    st.progress(v / 100, text=f"certeza {v}% · dúvida {100 - v}%")


async def texto_fontes(ids: list[str]) -> dict[str, str]:
    out = {}
    for i in ids:
        try:
            out[i] = await comum.chamar_mcp("obter_fonte", {"identificador": i})
        except Exception as ex:
            out[i] = f"(não foi possível ler: {type(ex).__name__})"
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def textos_fontes(ids: tuple) -> dict[str, str]:
    return asyncio.run(texto_fontes(list(ids)))


def mostrar_fontes(citadas: list[str], recuperadas: list[str] | None = None):
    if not citadas:
        st.caption("Nenhuma fonte citada.")
    textos = textos_fontes(tuple(citadas)) if citadas else {}
    for f in citadas:
        ok = recuperadas is None or f.upper() in recuperadas
        with st.expander(f"📖 {f}" + ("" if ok else " ⚠️ não estava entre as recuperadas")):
            st.markdown(textos.get(f, ""))
    if recuperadas:
        st.caption("Recuperadas pela busca: " + ", ".join(recuperadas))


def motivos_revisao(r: dict) -> list[str]:
    m = []
    if (r.get("alertas") or {}).get("injecao"):
        m.append("suspeita de prompt injection no texto")
    if (r.get("alertas") or {}).get("sem_busca"):
        m.append("o agente não consultou as fontes")
    if r.get("certeza", 100) < comum.LIMIAR_CERTEZA and r.get("veredicto") != "fora_competencia":
        m.append(f"certeza abaixo de {comum.LIMIAR_CERTEZA}%")
    pl = r.get("placar") or {}
    if pl and max(pl.values()) / sum(pl.values()) < multiagente.CONSENSO:   # "consenso" vem arredondado
        m.append(f"júri dividido ({max(pl.values())}×{min(pl.values()) if len(pl) > 1 else 0})")
    if r.get("falhas_jurados"):
        m.append(f"{len(r['falhas_jurados'])} jurado(s) falharam")
    if r.get("veredicto") == "fora_competencia":
        m.append("fora da competência do júri: volta ao professor")
    return m


def alertas(caso: str):
    san = comum.sanitizar(caso)
    a, b = st.columns(2)
    if comum.suspeita_injecao(caso):
        a.warning("🛡️ **Suspeita de prompt injection**: o caso será julgado, mas vai para a revisão humana.")
    if comum.tem_dado_pessoal(san):
        b.info("🔒 Dados pessoais foram mascarados antes de chegar ao modelo.")
    with st.expander("Texto que o modelo recebe (depois dos guardrails)"):
        st.text(san)


def painel_final(r: dict, esperado: str | None, segundos: float):
    st.subheader("Decisão")
    c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
    c1.markdown(f"### {selo(r['veredicto'])}")
    if esperado:
        c1.caption(("✅ igual ao rótulo do caso" if r["veredicto"] == esperado else f"❌ rótulo do caso: {esperado}"))
    with c2:
        certeza(r.get("certeza"))
    c3.metric("Tokens", f"{int(r.get('tokens', 0)):,}".replace(",", "."))
    c3.caption(f"{r.get('chamadas_llm', '?')} chamadas ao LLM")
    c4.metric("Tempo", f"{segundos:.1f} s")
    m = motivos_revisao(r)
    if r.get("humano"):
        st.error("👩‍⚖️ **Revisão humana recomendada**: " + "; ".join(m or ["certeza baixa"]))
    else:
        st.success("Sem pedido de revisão humana.")
    st.markdown("**Justificativa**")
    st.write(r.get("justificativa", ""))
    if "votos" in r:
        if r.get("rodadas"):
            st.caption("Júri: os jurados são leigos e não citam lei; a base legal está na explicação "
                       "do juiz-presidente.")
        else:
            st.markdown("**Fonte do handoff**")
            mostrar_fontes(r.get("fontes", []))
    else:
        st.markdown("**Fontes citadas**")
        mostrar_fontes(r.get("fontes", []), r.get("recuperadas"))


# ================================================================ júri ao vivo
class PalcoJuri:
    """Desenha o júri e atualiza a cada evento de multiagente.rodar(aviso=...)."""

    def __init__(self, cenario: str, modelo: str):
        self.cenario, self.modelo = cenario, modelo
        st.subheader("1 · Juiz-presidente")
        self.jp = st.empty()
        self.jp.info("aguardando…")
        self.titulo = {1: st.empty()}
        self.vagas = {1: self._grade()}
        self.placar = {1: st.empty()}
        self.area2 = st.container()

    def _grade(self) -> list:
        linhas = [st.columns(4), st.columns(4)]
        vagas = [c.empty() for c in linhas[0]] + [c.empty() for c in linhas[1][:3]]
        for i, v in enumerate(vagas):
            nome, f = _por_porta(i)
            with v.container(border=True):
                st.markdown(f"**{f['nome']}**  \n<small>{f['profissao']}</small>", unsafe_allow_html=True)
                st.caption("⏳ aguardando")
        return vagas

    def __call__(self, evento: str, d: dict):
        getattr(self, "_" + evento, lambda d: None)(d)

    def _triando(self, d):
        self.jp.info("🔎 analisando a competência e formulando os quesitos…")

    def _triagem(self, d):
        t = d["triagem"]
        with self.jp.container(border=True):
            if not t:
                st.warning("Triagem sem resposta estruturada: o júri segue sem quesitos.")
                return
            a, b = st.columns([3, 1])
            a.markdown(f"**Crime imputado:** {t['crime']}")
            b.markdown(":green-badge[vai a júri]" if t["competencia_juri"] else ":gray-badge[fora do júri]")
            st.markdown(f"**Motivo:** {t['motivo']}")
            if t.get("etiquetas") and t["competencia_juri"]:
                st.markdown("**Temas do caso** (puxam as lembranças dos jurados): "
                            + " ".join(f":blue-badge[{e}]" for e in t["etiquetas"]))
            if t.get("quesitos"):
                st.markdown("**Quesitos (CPP-483):**\n" + "\n".join(f"{i}. {q}" for i, q in enumerate(t["quesitos"], 1)))
            if t.get("explicacao") and t["competencia_juri"]:
                with st.expander("🗣️ Explicação aos jurados (CPP-484): o que os leigos recebem no lugar da lei",
                                 expanded=True):
                    st.write(t["explicacao"])
            st.caption(f"`{multiagente.JUIZ_PRESIDENTE_MODEL or multiagente.LLM}` · {d['tokens']} tokens")
        if t["competencia_juri"] is False:
            for v in self.vagas[1]:
                v.empty()
            self.titulo[1].info("↩️ Handoff: o caso não é da competência do júri e volta ao professor. "
                                "Os jurados não são convocados.")

    def _convocado(self, d):
        self.titulo[1].subheader("2 · Conselho de sentença (jurados leigos, votos incomunicáveis)")

    def _votando(self, d):
        nome, f = _por_porta(d["i"])
        with self.vagas[d["rodada"]][d["i"]].container(border=True):
            st.markdown(f"**{f['nome']}**  \n<small>{f['profissao']}</small>", unsafe_allow_html=True)
            st.caption("✍️ votando…")

    def _voto(self, d):
        nome, f = _por_porta(d["i"])
        v = d["voto"]
        with self.vagas[d["rodada"]][d["i"]].container(border=True):
            st.markdown(f"**{f['nome']}**  \n<small>{f['profissao']}</small>", unsafe_allow_html=True)
            if "erro" in v:
                st.error(f"falhou: {v['erro']}")
                return
            st.markdown(selo(v["veredicto"]))
            certeza(v["certeza"])
            if v.get("impressao"):
                st.markdown(f"*“{v['impressao']}”*")
            st.write(v["justificativa"])
            with st.expander("Lembranças"):
                for l in v.get("lembrancas", []) or ["(nenhuma)"]:
                    if isinstance(l, dict):     # busca híbrida: mostra por que foi lembrada
                        st.markdown(f"> {l['texto']}")
                        st.caption(f"{l['id']} · {l['porque']}")
                    else:
                        st.markdown(f"> {l}")
            with st.expander("Quem é"):
                st.markdown(f.get("perfil", ""))
            st.caption(f"`{v.get('modelo', '?')}` · {v.get('tokens', 0)} tokens")

    def _placar(self, d):
        pl = d["placar"]
        txt = f"**Placar da {d['rodada']}ª rodada:** {pl.get('culpado', 0)} culpado × {pl.get('inocente', 0)} inocente"
        self.placar[d["rodada"]].markdown(txt + f" → {selo(d['vencedor'])}")

    def _deliberacao(self, d):
        with self.area2:
            st.subheader("3 · Deliberação (2ª rodada)")
            st.caption("Júri dividido: cada jurado lê os argumentos anônimos dos outros e pode mudar o voto.")
            self.vagas[2] = self._grade()
            self.placar[2] = st.empty()


# ================================================================ julgamento em segundo plano
# Trocar de página no Streamlit interrompe a execução da página. Por isso o julgamento roda numa
# thread própria e a página só ACOMPANHA: os eventos do júri ficam guardados e são redesenhados
# a cada segundo. Dá para ir à página dos jurados e voltar sem perder o julgamento.
@dataclass
class Julgamento:
    arq: str
    modo: str
    texto: str
    nome: str                      # c22, ou "caso novo"
    esperado: str | None
    cenario: str
    modelo: str
    chaves: dict = field(default_factory=dict, repr=False)   # da sessão; nunca exibidas
    eventos: list = field(default_factory=list)
    resultado: dict | None = None
    erro: str = ""
    t0: float = field(default_factory=time.perf_counter)
    segundos: float = 0.0
    fim: bool = False

    def iniciar(self):
        threading.Thread(target=self._rodar, daemon=True).start()

    def _rodar(self):
        llm.CHAVES_SESSAO.set(self.chaves)    # thread própria: as chaves valem só para ela
        try:
            if self.arq == "juri":
                self.resultado = asyncio.run(multiagente.rodar(
                    self.texto, modo=self.modo, aviso=lambda e, d: self.eventos.append((e, d))))
            else:
                self.resultado = asyncio.run((workflow if self.arq == "workflow" else agente).rodar(self.texto))
        except Exception as ex:
            self.erro = f"{type(ex).__name__}: {ex}"
        self.segundos = time.perf_counter() - self.t0
        self.fim = True

    def decorrido(self) -> float:
        return self.segundos if self.fim else time.perf_counter() - self.t0


ROTULO_ARQ = {"workflow": "Workflow: guardrails → busca → decisão → reflexão",
              "agente": "Agente: decide sozinho quando e o que buscar", "juri": "Júri"}


def mostrar_julgamento(j: Julgamento):
    alertas(j.texto)
    if j.arq == "juri":
        palco = PalcoJuri(j.cenario, j.modelo)
        for evento, dados in list(j.eventos):
            palco(evento, dados)
    else:
        st.status(ROTULO_ARQ[j.arq] + (" ✔" if j.fim else " …"), expanded=False,
                  state="complete" if j.resultado else "error" if j.erro else "running")
        if j.resultado:
            r = j.resultado
            st.caption(f"{r.get('buscas', 0)} buscas" if j.arq == "agente"
                       else f"{r.get('revisoes', 0)} revisão(ões) da reflexão")
    if j.erro:
        st.error(f"Erro ao julgar: {j.erro}")
    elif j.resultado:
        st.divider()
        painel_final(j.resultado, j.esperado, j.segundos)
    else:
        st.caption(f"⏳ {j.decorrido():.0f} s · pode abrir a página dos jurados: o julgamento continua.")


@st.fragment(run_every=1.5)
def acompanhar():
    j = st.session_state["julgamento"]
    mostrar_julgamento(j)
    if j.fim:
        st.rerun()          # redesenha a página inteira uma vez, já sem atualização periódica


@st.fragment(run_every=2)
def andamento_lateral():
    j = st.session_state.get("julgamento")
    if not j:
        return
    if j.fim:
        st.success(f"✅ {j.nome} julgado ({ROTULO_ARQ[j.arq].split(':')[0].lower()}): veja em *Julgar ao vivo*")
    else:
        votos = sum(1 for e, _ in j.eventos if e == "voto")
        st.info(f"⏳ julgando {j.nome} · {j.decorrido():.0f} s" + (f" · {votos} voto(s)" if j.arq == "juri" else ""))


# ================================================================ páginas
def pagina_julgar(amb: dict):
    st.title("Julgar um caso ao vivo")
    st.caption("Os casos são **hipotéticos**. O texto vai para o modelo escolhido na barra lateral.")

    opcoes = ["✍️ Escrever um caso novo"] + [f"{c['id']} · {c['categoria']} · rótulo: {c['esperado']}" for c in casos()]
    escolha = st.selectbox("Caso", opcoes, index=1)
    caso_ref = None if escolha.startswith("✍️") else casos()[opcoes.index(escolha) - 1]
    texto = st.text_area("Texto do caso", value=caso_ref["texto"] if caso_ref else "", height=180,
                         key=f"texto_{escolha}")
    if caso_ref and caso_ref.get("nota"):
        st.caption(f"Nota do grupo: {caso_ref['nota']}")

    c1, c2 = st.columns([3, 2])
    arq = c1.radio("Arquitetura", ["workflow", "agente", "juri"], horizontal=True, index=2,
                   format_func={"workflow": "1 · Workflow", "agente": "2 · Agente único",
                                "juri": "3 · Júri (juiz + 7 jurados A2A)"}.get)
    modo = c2.radio("Modo do júri", ["incomunicavel", "deliberacao"], horizontal=True, disabled=arq != "juri",
                    format_func={"incomunicavel": "Incomunicável (Brasil)", "deliberacao": "Deliberação se 4×3"}.get,
                    help="**Incomunicável (Brasil):** cada jurado vota uma vez, sozinho, sem saber o voto "
                         "dos outros (CPP-466). Vence a maioria, mesmo 4×3.\n\n"
                         "**Deliberação se 4×3 (estilo EUA):** a 1ª rodada é igual. Se o placar sair 4×3, "
                         "há uma 2ª rodada: cada jurado lê os votos e as justificativas dos outros, sem os "
                         "nomes, e pode mudar de ideia. Vale o placar da 2ª rodada. Custa mais tokens e tempo.")

    faltando = [] if amb["mcp"] else ["o servidor MCP"]
    if arq == "juri" and amb["jurados"] < 7:
        faltando.append(f"os jurados ({amb['jurados']}/7 no ar)")
    if faltando:
        st.warning("Suba " + " e ".join(faltando) + " na barra lateral.")
    bloqueado = arq == "juri" and amb["divergente"]
    if bloqueado:
        st.error("Os jurados estão com outro modelo: reinicie-os na barra lateral para julgar com o "
                 "modelo escolhido.")
    j = st.session_state.get("julgamento")
    rodando = bool(j and not j.fim)
    if st.button("⚖️ Julgar", type="primary",
                 disabled=bool(faltando) or bloqueado or rodando or not texto.strip(),
                 help="um julgamento por vez" if rodando else None):
        j = Julgamento(arq, modo, texto, caso_ref["id"] if caso_ref else "caso novo",
                       caso_ref["esperado"] if caso_ref else None, amb["cenario"], amb["modelo"],
                       chaves=amb["chaves"])
        st.session_state["julgamento"] = j
        j.iniciar()
        st.rerun()          # redesenha já com o botão bloqueado e o andamento na barra lateral
    if not j:
        return
    st.divider()
    st.markdown(f"**{j.nome}** · {ROTULO_ARQ[j.arq].split(':')[0]}"
                + (f" ({j.modo})" if j.arq == "juri" else "") + f" · `{j.modelo}`")
    if j.fim:
        mostrar_julgamento(j)
    else:
        acompanhar()


def _barras(valores: dict, justificativas: dict):
    for k, v in valores.items():
        st.progress(int(v) / 5, text=f"{k.replace('_', ' ')}: {v}/5")
        if justificativas.get(k):
            st.caption(justificativas[k])


def pagina_jurados(amb: dict):
    st.title("Os 7 jurados")
    st.caption("Pessoas comuns e fictícias. Cada jurado é um servidor A2A próprio, com perfil, skill, "
               "vivências e (nos cenários B e C) modelo próprios. O orquestrador só vê o Agent Card.")
    f = fichas()
    nome = st.radio("Jurado", list(f), horizontal=True, format_func=lambda n: f[n]["nome"].split()[0])
    j = f[nome]
    a, b = st.columns([3, 2])
    with a:
        st.header(j["nome"])
        st.markdown(f"**{j['profissao']}** · {j['idade']} · {j['origem']}")
        st.markdown(j["perfil"])
    with b:
        st.subheader("Agent Card (público)")
        st.caption("O que o orquestrador enxerga: nome, descrição e skill. Nunca o prompt nem o modelo.")
        try:
            card = multiagente.card(f"http://127.0.0.1:{j['porta']}") if porta_aberta(j["porta"]) else None
        except Exception:
            card = None
        st.json(card or {"name": j["card"].get("name"), "description": j["card"].get("description"),
                         "skills": [{"name": j["skill"].get("name"), "description": j["skill"].get("description")}],
                         "(offline)": "jurado fora do ar; card montado a partir da ficha"}, expanded=False)
        st.subheader("Modelo por cenário")
        st.table({c: [modelo_do_jurado(nome, c, amb["modelo"])] for c in "ABC"})

    t1, t2, t3 = st.tabs(["Forma de avaliar (skill)", "Traços e atitudes", f"Vivências ({len(j['vivencias'])})"])
    with t1:
        st.markdown(f"**{j['skill'].get('name', '')}** — {j['skill'].get('description', '')}")
        st.markdown(j["skill_corpo"])
    with t2:
        tr = j["tracos"]
        just = tr.get("justificativas", {})
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Big Five** (1–5)")
            _barras(tr.get("big_five", {}), just)
        with c2:
            st.markdown("**Atitudes de jurado** (1–5)")
            _barras(tr.get("atitudes", {}), just)
        st.caption("Traços são tendências, não regras de voto (config/juri.yaml, regras_jurados).")
    with t3:
        st.caption("Lembranças fictícias. Em cada caso, só 2 entram no prompt do jurado, escolhidas por busca híbrida: "
                   "temas do caso (dados pelo juiz-presidente) + semântica + palavras-chave (BM25).")
        for v in j["vivencias"]:
            with st.expander(f"{v['id']} · {v.get('temas', '')} · puxa para: {v.get('puxa_para', '—')}"):
                st.markdown(v["texto"])
                if v.get("inspirada_em"):
                    st.caption(f"Inspirada em: {v['inspirada_em']}")


amb = barra_lateral()
pg = st.navigation([st.Page(lambda: pagina_julgar(amb), title="Julgar ao vivo", icon="⚖️", url_path="julgar"),
                    st.Page(lambda: pagina_jurados(amb), title="Jurados", icon="👥", url_path="jurados")])
pg.run()
