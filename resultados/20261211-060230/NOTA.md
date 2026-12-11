# Rodada PARCIAL e interrompida: cenário B local (11/12/2026)

**Não usar como resultado final do cenário B.** Guardada só como registro.

- O que rodou: arquitetura 3, modo incomunicável (`juri`), casos c01–c15 (15 de 34), 1 repetição.
  O modo deliberação (`juri_delib`) não chegou a começar.
- Modelos (cenário B local, `modelos: B` dos perfis): jurados 1 e 5 com `qwen3.5:4b`; jurados 2, 4
  e 7 com `gemma-4-E2B` (Q4_K_M); jurados 3 e 6 com `qwen3.5:9b`. Juiz-presidente: `gemma4:12b`.
  Tudo no Ollama, na iGPU local (Radeon 780M).
- **Por que demorou:** ~4,6 min por caso em média (3,6–8,5 min). Os três modelos se revezam na
  memória da iGPU, que não comporta todos ao mesmo tempo. A rodada completa (34 casos × 2 modos)
  levaria ~5–8 h.
- **Por que foi interrompida:** pelo tempo. Decidimos levar os testes para API (Gemini e
  ModelScope; ver `docs/TAREFAS.md`, T2 e T10). Os cenários serão refeitos lá, com outros modelos.
- O que já dá para ver (amostra pequena, só casos c01–c15): 13/15 de acerto, ~23,7 mil tokens
  por caso, e **7 de 15 placares 4×3**. Na linha de base (cenário A, T1) não houve nenhum 4×3.
  Modelos diferentes discordam bem mais, como esperado.
