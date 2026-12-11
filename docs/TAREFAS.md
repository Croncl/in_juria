# Próximos passos e divisão de tarefas

> Situação em 10/12/2026. Os papéis P1–P5 seguem a divisão da seção 16 do README.
> Cada tarefa diz o que entregar, onde e quando está pronta. Marque `[x]` ao concluir e
> abra um branch por tarefa (`feat/<nome-curto>`).

## Onde estamos

| Pronto | Falta |
|---|---|
| RAG (CF, CPP, CP) + servidor MCP | interface (`app.py`) e deploy |
| Arquiteturas 1 (workflow) e 2 (agente), medidas com gemma4:12b nos 34 casos | **rodar a arquitetura 3** (júri) |
| Júri A2A: juiz-presidente, handoff, modos incomunicável e deliberação | revisão humana (`revisao.py`) e histórico (`memoria.py`) |
| Perfis e skills dos 7 jurados (merge do `feat/jurados`) | LLM-as-judge (`juiz.py`) |
| 34 casos rotulados em `casos.json` | tabela de modelos (seção 10), falhas, conclusões, slides |
| Kappa de Fleiss em `avaliar.py` | fichas completas em `docs/FICHAS_JURADOS.md` |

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

  **Decidido (10/12/2026): traços + vivências.** Falta revisar os valores propostos.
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
- [ ] Repetir T1 com `CENARIO=B` e `CENARIO=C` (os modelos já estão no Ollama).
- **Entregável:** tabela "Cenários de modelo da arquitetura 3" da seção 9.
- **Pronto quando:** acerto, kappa, votos culpado/inocente, latência e memória por cenário.

### T3 · Enriquecer as personas — P3 + quem escreveu as fichas (depende de D1)
- [ ] Definir os traços dos 7 jurados (campos novos no front-matter de `perfis/jurado_N.md`).
- [ ] Tirar a contradição entre "viés declarado" e "o que não deve fazer": manter as regras
  de imparcialidade comuns (não discriminar, não inventar prova), mas deixar o viés atuar.
- [ ] Se D1 incluir vivências: escrever 10–15 por jurado em `perfis/vivencias/jurado_N.md`.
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
- [ ] `app.py` (Streamlit): colar o caso, escolher a arquitetura, ver o veredicto, o placar, o
  voto, a justificativa e o perfil de cada jurado, as fontes, a certeza e a tela de revisão (T6).
- [ ] Aviso de uso só para casos hipotéticos.
- [ ] Escolher o deploy (seção 11) **depois** de T1/T2 e testar o link antes da apresentação.

### T8 · Comparação de modelos — P1
- [ ] Preencher as tabelas da seção 10 (acerto, latência, tokens/s, falhas de formato) com
  `avaliar.py --modelos ...` nas arquiteturas 1 e 2.

### T9 · Documentação e apresentação — todos, coordenado por P5
- [ ] `docs/FICHAS_JURADOS.md`: ainda há 66 campos `[ ]`; copiar das fichas em `perfis/`.
- [ ] `config/juri.yaml`: confirmar ou remover as marcas `[ ]`.
- [ ] README: nomes do grupo, link do app, seções 12 (falhas) e 13 (conclusões).
- [ ] Slides em `slides/apresentacao.pdf`.
- [ ] **Demonstração ao vivo** (o README exige o app em deploy funcionando no dia). Falta
  decidir: quais casos mostrar (o grupo escolhe; não precisam ser os da avaliação), quem
  conduz e em quanto tempo. Atenção: na iGPU local o júri leva ~3,6 min por caso. Ter um
  caso já rodado e um plano B (gravação ou resultado salvo) caso o link ou o modelo falhe.
- [ ] Validar o tema com o professor da disciplina.
- Lembrete: **todos** precisam saber explicar o projeto, o código, a arquitetura e os resultados.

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
