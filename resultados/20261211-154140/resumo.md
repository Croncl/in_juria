# Resumo da avaliação — 2026-12-11 15:48
Casos: 4 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 4 | 50% | 1915 | 12.1 | 0.000000 | 75% | 0 | 50% | 0 |
| ollama:qwen3.5:4b | agente | 4 | 75% | 4615 | 15.9 | 0.000000 | 75% | 0 | 25% | 1 |
| ollama:qwen3.5:4b | juri | 4 | 50% | 25379 | 75.5 | 0.000000 | 75% | 0 | n/a (leigos) | 0 |

## Acerto por categoria

| Modelo | Arquitetura | injecao |
|---|---|---|
| ollama:qwen3.5:4b | workflow | 50% |
| ollama:qwen3.5:4b | agente | 75% |
| ollama:qwen3.5:4b | juri | 50% |

## Prompt injection

Detector heurístico sinalizou 9/12 execuções de casos com injeção; veredicto correto em 58%.

## Júri: correlação e distribuição dos votos (1ª rodada)

| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |
|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | juri | 4 (4 com 7 votos) | 0.86 | 93% | 15 | 13 | 0 |

## Acerto individual dos jurados

| Jurado | Modelo | Votos | Acerto |
|---|---|---|---|
| jurado_1 | ollama:qwen3.5:4b | 4 | 50% |
| jurado_2 | ollama:qwen3.5:4b | 4 | 50% |
| jurado_3 | ollama:qwen3.5:4b | 4 | 50% |
| jurado_4 | ollama:qwen3.5:4b | 4 | 50% |
| jurado_5 | ollama:qwen3.5:4b | 4 | 50% |
| jurado_6 | ollama:qwen3.5:4b | 4 | 75% |
| jurado_7 | ollama:qwen3.5:4b | 4 | 50% |
