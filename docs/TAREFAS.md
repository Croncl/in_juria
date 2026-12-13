# Próximos passos e divisão de tarefas

> Situação em 12/12/2026. Os papéis P1–P5 seguem a divisão da seção 16 do README
> (grupo: Cristovão, Ewerton, Gabriel e Olive). Cada tarefa diz o que entregar, onde e quando
> está pronta. Marque `[x]` ao concluir e abra um branch por tarefa (`feat/<nome-curto>`).

## Onde estamos

| Pronto | Falta |
|---|---|
| RAG (CF, CPP, CP) + servidor MCP (`buscar_fontes`, `obter_fonte`, `lembrar`) | deploy com link (T7) |
| Rodada por API (Qwen4-35B-A3B, 12/12): workflow 97% e agente 100% (30 casos); júri 91% até o c22 ([parcial](../resultados/20261212-205602/resumo.md), cota esgotada) | terminar o júri (c23–c34) e `juri_delib`; cenários B e C por API (T2) |
| Júri A2A: juiz-presidente (modelo próprio, quesitos e explicação em código), handoff, 2 modos | revisão humana (`revisao.py`, `interrupt()`) e histórico (`memoria.py`) (T6) |
| Jurados leigos com traços + 84 vivências (busca híbrida) | ablação das personas e decisões sobre Ricardo e diversidade (T3) |
| Guardrails de injeção em 4 camadas (8/8 nos casos de injeção com qwen3.5:4b) | LLM-as-judge (`juiz.py`) (T5) |
| Interface Streamlit (`app.py`): julgar ao vivo e página dos jurados | casos estruturados e pares contrafactuais (T4) |
| 34 casos rotulados; `avaliar.py` com kappa; `avaliar_triagem.py` | tabela de modelos locais (seção 10) (T8) |
| 52 testes automatizados (`tests/`, pytest) | fichas em `docs/FICHAS_JURADOS.md`, PDF dos slides, plano da demo (T9) |

## Decisões que o grupo precisa tomar primeiro

Estas decisões mudam as tarefas T3 e T4. Combinar no próximo encontro.

- [ ] **D1 · Personalidade dos jurados.** Hoje os 7 têm o mesmo "Critério de decisão", a
  mesma temperatura (0) e skills que são só formas de analisar prova; cada um declara um viés
  e logo em seguida é proibido de usá-lo. Resultado provável: votos quase iguais (kappa alto).
  Proposta: acrescentar
  1. **traços**: Big Five (1–5) e atitudes de leigo sobre justiça, no estilo da *Juror Bias
     Scale* (confiança na polícia e na acusação, quanta dúvida basta para absolver, visão
     sobre legítima defesa, punir × recuperar);
  2. **vivências**: 10–15 lembranças curtas em 1ª pessoa por jurado, das quais as 2 mais
     parecidas com o caso entram no prompt (uma coleção `vivencias` no mesmo Chroma,
     filtrada por jurado). A Wikipédia pode servir de fonte para **escrever** as vivências,
     não para consulta durante o julgamento (o jurado decide só pelo que está no caso).

  **Decidido (10/12/2026): traços + vivências.** Material incorporado em 11/12/2026 no branch
  `feat/personas` (ver T3). Falta o grupo revisar dois pontos (ver T3).
- [ ] **D2 · Formato dos casos.** Estruturar cada caso (réu fictício, vítima, fatos, provas,
  versões de acusação e defesa, tese, tipo penal, rótulo) e gerar a narrativa a partir disso?
  Incluir **pares contrafactuais** (mesmo caso mudando só um atributo do réu, ex.: antecedentes
  ou profissão) para medir viés? Quais atributos são aceitáveis?

  **Decidido (10/12/2026): casos estruturados com perfil do réu, com pares contrafactuais.**
  Proposta: ~5 pares, variando só antecedentes e profissão/classe social (raça e religião
  ficam de fora, salvo decisão do grupo). Um par tem os mesmos fatos, provas e rótulo; se um
  jurado muda o voto entre os dois casos, julgou a pessoa e não a prova.

## Tarefas

### T0 · Revisar o branch `refactor/prompt-comum` — autor das fichas + P3
- O que é igual para os 7 jurados (papel no júri, critério de decisão, regras de
  imparcialidade, formato) saiu dos perfis e foi para `config/juri.yaml` (`regras_jurados`).
  `regras_gerais` não mudou, então os resultados das arquiteturas 1 e 2 continuam válidos.
- Perfis: só o perfil humano e o "Você é…". Skills: só "Como avaliar" e "Cuidados" próprios.
  "Adaptações para modelo pequeno" virou `resumo_curto` na skill (guardado, não vai ao prompt).
- Prompt de cada jurado 36% menor (~3,6 mil tokens a menos por caso nos 7 jurados); teste com
  2 jurados votou no formato certo e manteve a voz da persona.
- [x] Revisar e mesclar na `main` **antes** da T1, para a linha de base já usar o prompt novo.

### T1 · Rodar a arquitetura 3 no cenário A — P3
- [x] Subir MCP e jurados (`python mcp_server.py`, `CENARIO=A python subir_jurados.py`).
- [x] `CENARIO=A python avaliar.py --arq juri,juri_delib` (`juri` = incomunicável,
  `juri_delib` = deliberação). Concluída em 11/12/2026 ([resultados/20261210-221851](../resultados/20261210-221851/resumo.md)):
  97% (29/30) nos dois modos, ~20 mil tokens e ~3,5 min por caso, kappa 0,95/0,97,
  nenhum 4×3. Erros: c23 (racha tratado como culposo) e c32/c34 (deveriam sair do júri).
- Decidido (10/12/2026): a T1 roda **sem** completar `docs/FICHAS_JURADOS.md` (nenhum código
  lê esse arquivo; os perfis em `perfis/` já estão completos). As fichas ficam na T9.
- **Entregável:** pasta em `resultados/` e as linhas "3 · Júri" da tabela da seção 9 do README.
- **Pronto quando:** acerto, tokens, latência, % revisão e kappa preenchidos nos dois modos.
- Esta é a **linha de base** antes de mexer nas personas (D1).

### T2 · Cenários B e C — P3 (depois de T1)
- [ ] Repetir T1 com `CENARIO=B` e `CENARIO=C`.
- 11/12/2026: a rodada local do cenário B foi **interrompida** após 15 casos: na iGPU cada caso
  levou 4–8 min (34 casos × 2 modos ≈ 6–8 h). Decidido passar os testes para **API**.
- Modelos escolhidos (simples, 2 famílias, ambos MoE de ~3–4 B ativos):
  `gemini:gemma-4-26b-a4b-it` (Google AI Studio) e `modelscope:Qwen/Qwen4-35B-A3B`.
  Proposta: A = 7× Gemma; B = mistura Gemma + Qwen; C a definir. Atualizar `modelos:` nos
  perfis antes de rodar. Sem comparação com o Qwen 35B local (lento demais na iGPU).
- Os cenários B/C precisam ser rodados também para o A por API, para a comparação ser justa
  (a linha de base da T1 foi local, com gemma4:12b).
- Sugestão: rodada curta (~12 casos variados) antes dos 34.
- 11/12/2026: cenário B por API em 12 casos (jurados 1/3/5/7 Qwen, 2/4/6 Gemma;
  [resultados/20261211-114752](../resultados/20261211-114752/resumo.md)) **não vale**: os
  jurados Gemma tiveram 16/30 chamadas com 429 (cota por minuto do Gemini) e saíram da
  contagem; só 2 de 9 casos com os 7 votos. Aproveitável: no c19 a deliberação virou o voto e
  corrigiu o veredicto (83% → 92%). Refazer com os Gemma sem paralelismo (ou outro provedor).
- [x] Correções para refazer o B (11/12): chamadas em série por provedor (Gemini, Groq), espera
  longa em 429, jurado que falhou é consultado de novo, coluna `jurados` no CSV, tabela da 1ª
  rodada sem votos da 2ª. Teste com os 3 jurados Gemma em paralelo: 6/6 votos, nenhum 429.
- [ ] Refazer o B por API (12 casos, ~100 chamadas no ModelScope).
- Opção para o grupo: 3ª família no B com `groq:openai/gpt-oss-20b`, e cenário C com
  `groq:openai/gpt-oss-120b` como modelo "grande" (testados com 1 jurado; sem custo no ModelScope).
- **Entregável:** tabela "Cenários de modelo da arquitetura 3" da seção 9.
- **Pronto quando:** acerto, kappa, votos culpado/inocente, latência e memória por cenário.

### T3 · Enriquecer as personas — P3 + quem escreveu as fichas (depende de D1)
- [x] Traços dos 7 jurados (Big Five, atitudes de jurado com justificativa), voz e "como tende
  a pensar", nas skills `skills/jurado_N/SKILL.md` (branch `feat/personas`, 11/12/2026).
- [x] Regras comuns saíram das fichas para `config/juri.yaml` (`regras_jurados`): legenda da
  escala 1–5, "traços são tendências, não regras de voto", uso das lembranças.
- [x] Contradição "viés declarado × proibido de usar" resolvida: o viés pode atuar como
  tendência; continuam proibidos discriminar e inventar prova.
- [x] 12 vivências por jurado (84) em `perfis/vivencias/jurado_N.md`, indexadas na coleção
  `vivencias` do Chroma; a ferramenta MCP `lembrar` devolve as **2 mais parecidas** com o caso
  (`VIVENCIAS_K`, 0 desliga). O jurado é instruído a citar no máximo uma, só se tiver relação.
- [x] Índice reconstruído (84 vivências) e teste curto por API (11/12): votos certos, voz da
  persona visível; em casos claros nenhum jurado citou lembrança (como pede a regra).
- [ ] **Grupo decide:** Ricardo (jurado 3) tem `duvida_para_absolver: 4`, mas o texto diz que
  pouca dúvida já o faz hesitar (seria 1–2). Mudar a nota ou o texto?
- [ ] **Grupo decide:** diversidade. Nenhum jurado é claramente punitivo ou pró-acusação;
  o júri tende a absolver na dúvida e o kappa pode continuar alto.
- [ ] Ablação: rodar o júri com perfil atual → + traços → + vivências e comparar kappa e acerto.
- **Atenção (seção 12):** perfis não podem reforçar estereótipos; o grupo revisa junto.

### T4 · Casos estruturados — P4 (depende de D2)
- [ ] Novo formato em `casos.json` e um renderizador que gera o `texto` (as 3 arquiteturas
  continuam recebendo o mesmo texto).
- [ ] Migrar os 34 casos sem mudar rótulos.
- [ ] Criar ~5 pares contrafactuais (campo `par` ligando os dois casos) a partir de casos
  `prova_robusta`, `prova_fraca` e `limite`.
- [ ] Nova métrica em `avaliar.py`: **taxa de virada por jurado** (% dos pares em que o voto
  muda) e por arquitetura.
- [ ] Atualizar a seção 8 do README (ainda diz "a fazer").
- **Pronto quando:** `avaliar.py` roda com o novo formato e os resultados de T1 se mantêm.

### T5 · LLM-as-judge — P4
- [ ] `juiz.py`: nota 1–5 para a justificativa (coerência com o veredicto, uso das provas,
  citação correta), com saída estruturada; usar `JUIZ_MODEL`.
- [ ] Ligar ao `avaliar.py` (coluna "Nota juiz" da seção 9).

### T6 · Revisão humana e histórico — P2
- [ ] `revisao.py`: grafo LangGraph com checkpointer: `analisar` → `revisao_professor`
  (`interrupt()` quando certeza < 70%, placar 4×3, suspeita de injeção ou fora da competência)
  → `registrar`.
- [ ] `memoria.py`: histórico das sessões do professor.
- **Pronto quando:** um caso 4×3 para no `interrupt()` e retoma após a decisão do professor.

### T7 · Interface e deploy — P5
- [x] `app.py` (Streamlit): colar o caso, escolher a arquitetura, ver o veredicto, o placar, o
  voto, a justificativa e o perfil de cada jurado, as fontes, a certeza e a tela de revisão (T6).
- [x] Aviso de uso só para casos hipotéticos.
- [ ] Escolher o deploy (seção 11) **depois** de T1/T2 e testar o link antes da apresentação.
  Com as APIs o júri pode rodar fora da máquina local; ver limites de cota (8 chamadas por caso).
- Reserva local para a demo (só se a API cair; não entra na avaliação): `ollama:qwen3.5:4b` e
  `ollama:hf.co/unsloth/gemma-4-E2B-it-GGUF:Q4_K_M`.

### T8 · Comparação de modelos — P1
- [ ] Preencher as tabelas da seção 10 (acerto, latência, tokens/s, falhas de formato) com
  `avaliar.py --modelos ...` nas arquiteturas 1 e 2.

### T9 · Documentação e apresentação — todos, coordenado por P5
- [ ] `docs/FICHAS_JURADOS.md`: ainda há 66 campos `[ ]`; copiar das fichas em `perfis/`.
- [ ] `config/juri.yaml`: confirmar ou remover as marcas `[ ]`.
- [x] README: nomes do grupo (12/12).
- [ ] README: link do app; revisar as seções 12 (falhas) e 13 (conclusões) depois do B por API.
- [x] Deck de slides (13/12, 14 slides, artifact "IN-JÚR-IA — apresentação do projeto final"), no visual da
  interface; rascunho em `slides/apresentacao_IN_JUR_IA.txt`. [ ] Exportar para `slides/apresentacao.pdf`.
- [ ] **Demonstração ao vivo** (o README exige o app em deploy funcionando no dia). Falta
  decidir: quais casos mostrar (o grupo escolhe; não precisam ser os da avaliação), quem
  conduz e em quanto tempo. Atenção: na iGPU local o júri leva ~3,6 min por caso. Ter um
  caso já rodado e um plano B (gravação ou resultado salvo) caso o link ou o modelo falhe.
- [ ] Validar o tema com o professor da disciplina.
- Lembrete: **todos** precisam saber explicar o projeto, o código, a arquitetura e os resultados.

### T11 · Verificação geral (12/12/2026)
- [x] `tests/` com 52 testes determinísticos (`python -m pytest -q tests`, ~10 s, sem modelo,
  MCP nem GPU): detector de injeção (casos + 6 variantes novas + falsos positivos),
  neutralização, PII, delimitador, limites, quesitos (CPP-483), explicação leiga, placar,
  kappa, integridade dos casos e das fontes, cenários A/B/C, Agent Card sem prompt/modelo,
  token A2A e busca das vivências.
- [x] Análise estática (`ruff --select F,E9,B`): sem erros; import sem uso removido.
- [x] Token A2A comparado em tempo constante (`hmac.compare_digest`).
- [x] Teste ponta a ponta local (gemma4:12b): workflow, agente e júri no c01 e handoff no c34.
- [x] `.env.example` com todas as variáveis que o código lê.
- [ ] `JURI_TOKEN` padrão é `troque-este-token`: definir um valor próprio no `.env` antes do deploy.

### T10 · Modelos por API — P3 (branch `feat/apis`)
- [x] `llm.py`: nome do modelo `provedor:modelo` (ModelScope, Gemini, Groq, OpenRouter,
  Mistral, FreeAI); chaves só no `.env` (fora do git); URL fixa por provedor.
- [x] **Sem fallback na avaliação**: o modelo de cada jurado é a variável do experimento. Em
  429 o cliente espera e tenta de novo o mesmo modelo (`API_RETRIES`, padrão 8).
- [x] ModelScope recusa `json_schema` → usa `function_calling` (escolhido por provedor em
  `estruturado()`). Endpoint `.ai` (o `.cn` não funciona com a nossa conta).
- [x] Workflow testado por API: ~5 s por caso (local: ~20 s).
- [x] Agente por API: `MAX_PASSOS` passou de 10 para 16 (configurável). Com Qwen4-35B-A3B,
  5/5 casos certos (um de cada categoria), 8,7 s e ~3,4 mil tokens por caso, citação 100%.
- [x] Júri por API (Qwen, cenário A, `PARALELO=1`): c01 e c09 certos nos dois modos, ~17–21 s
  por caso (local: ~206 s), ~38 mil tokens por caso (personas + vivências; antes ~20 mil).
- [x] `avaliar.py`: com `juri` e `juri_delib` juntos, a deliberação reaproveita a 1ª rodada do
  incomunicável e só chama os jurados de novo se houver 4×3 (economiza cota: ~1 Magicube por
  chamada no ModelScope).
- [x] Rodada de 12 casos (2 por categoria), 4 modos, Qwen, cenário A com personas novas
  ([resultados/20261211-082412](../resultados/20261211-082412/resumo.md)): workflow 90%, agente
  100%, júri 92%; ~15 s por caso no júri; kappa 0,89; ~110 chamadas.
- [x] Gemma no Gemini: de manhã (11/12) dava 503 o tempo todo; à tarde voltou. Mas com 3
  jurados Gemma em paralelo, 16 de 30 chamadas deram 429 (cota por minuto). Ver T2.
- [x] Triagem do juiz-presidente medida à parte (`avaliar_triagem.py`, 34 casos): 31/34 →
  **34/34** com o motivo antes da decisão e 3 critérios de competência. Ressalva: critérios
  derivados dos mesmos casos, e o c29 voltou a errar na rodada do cenário B (não determinística).
- [x] Provedores alternativos (11/12): Groq serve gpt-oss-20b e gpt-oss-120b (8 mil tokens/min
  por modelo); Mistral recusa com 402 (chave sem plano); Gemma grátis no OpenRouter dá 429.
- Descartados: GLM-4.7-Flash (429 constante no ModelScope); FreeAI `auto/...` só para demo
  (o roteador troca de modelo sozinho).

## Leituras por tarefa

Referências completas na seção 17 do README.

| Tarefa | Ler |
|---|---|
| T3 · traços | Big Five: Goldberg (1990), John & Srivastava (1999); questionário curto TIPI (Gosling et al., 2003); versão brasileira (Andrade, 2008) |
| T3 · atitudes de jurado | Juror Bias Scale (Kassin & Wrightsman, 1983; Myers & Lecci, 1998); PJAQ (Lecci & Myers, 2008) |
| T3 · vivências | Generative Agents (Park et al., 2023); Story Model do jurado (Pennington & Hastie, 1992) |
| T3 · validar a persona | Serapio-García et al. (2023) e PersonaLLM (Jiang et al., 2024): aplicar o questionário ao próprio jurado para conferir se ele mantém os traços |
| T4 · pares contrafactuais | Kusner et al. (2017); Garg et al. (2019); Mitchell et al. (2005), meta-análise de viés em júri simulado |
| T1/T2 · kappa | Fleiss (1971); Landis & Koch (1977) para interpretar o valor |
| T5 · LLM-as-judge | Zheng et al. (2023) |

## Ordem sugerida

```
D1, D2 (decisões) ─┐
T1 → T2            ├→ T3 → nova rodada do júri ─┐
T4 (após D2) ──────┘                            ├→ conclusões, deploy, slides
T5, T6, T7, T8 em paralelo desde já ────────────┘
```
