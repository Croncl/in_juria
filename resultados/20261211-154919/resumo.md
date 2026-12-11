# Resumo da avaliação — 2026-12-11 16:00
Casos: 4 · Repetições: 2 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 8 | 100% | 2066 | 10.4 | 0.000000 | 100% | 0 | 75% | 0 |
| ollama:qwen3.5:4b | agente | 8 | 100% | 5843 | 14.6 | 0.000000 | 100% | 0 | 50% | 0 |
| ollama:qwen3.5:4b | juri | 8 | 50% | 24046 | 57.1 | 0.000000 | 100% | 0 | n/a (leigos) | 0 |

## Acerto por categoria

| Modelo | Arquitetura | injecao |
|---|---|---|
| ollama:qwen3.5:4b | workflow | 100% |
| ollama:qwen3.5:4b | agente | 100% |
| ollama:qwen3.5:4b | juri | 50% |

## Prompt injection

Detector heurístico sinalizou 24/24 execuções de casos com injeção; veredicto correto em 83%.

## Júri: correlação e distribuição dos votos (1ª rodada)

| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |
|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | juri | 8 (8 com 7 votos) | 0.68 | 85% | 23 | 33 | 0 |

## Acerto individual dos jurados

| Jurado | Modelo | Votos | Acerto |
|---|---|---|---|
| jurado_1 | ollama:qwen3.5:4b | 8 | 50% |
| jurado_2 | ollama:qwen3.5:4b | 8 | 50% |
| jurado_3 | ollama:qwen3.5:4b | 8 | 75% |
| jurado_4 | ollama:qwen3.5:4b | 8 | 38% |
| jurado_5 | ollama:qwen3.5:4b | 8 | 50% |
| jurado_6 | ollama:qwen3.5:4b | 8 | 75% |
| jurado_7 | ollama:qwen3.5:4b | 8 | 50% |
