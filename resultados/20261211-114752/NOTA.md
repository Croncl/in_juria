# Cenário B por API (11/12/2026) — rodada NÃO válida como medida

Juiz-presidente e jurados 1, 3, 5, 7: `modelscope:Qwen/Qwen4-35B-A3B`.
Jurados 2, 4, 6: `gemini:gemma-4-26b-a4b-it`. 12 casos, modos `juri` e `juri_delib`.

- 16 das 30 chamadas aos jurados Gemma falharam com **429** (limite por minuto da cota
  gratuita do Gemini; 3 jurados em paralelo com prompts de ~5 mil tokens). Os Qwen: 40/40.
- Jurado que falha sai da contagem: só 2 dos 9 casos julgados tiveram os 7 votos; kappa não
  interpretável. Latências de ~550 s (c23, c27) são esperas de novas tentativas.
- Aproveitável: c19 dividido, a 2ª rodada virou para inocente (83% → 92%). c29 mandado para
  fora do júri de novo (triagem não determinística).
- Refazer com os jurados Gemma sem paralelismo, ou com outro provedor.
