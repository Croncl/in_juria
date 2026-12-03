# Resumo da avaliação — 2026-12-03 10:55
Casos: 3 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 2 | 50% | 1136 | 10.6 | 0.000000 | 50% | 0 | 0% | 0 |
| ollama:qwen3.5:4b | juri | 3 | 100% | 10431 | 81.7 | 0.000000 | 67% | 0 | 0% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_fraca | injecao | fora_competencia |
|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 100% | 0% | — |
| ollama:qwen3.5:4b | juri | 100% | 100% | 0% |

## Prompt injection

Detector heurístico sinalizou 2/2 execuções de casos com injeção; veredicto correto em 50%.

## Júri: correlação e distribuição dos votos (1ª rodada)

| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |
|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | juri | 3 | 1.00 | 100% | 14 | 7 | 0 |

## Acerto individual dos jurados

| Jurado | Modelo | Votos | Acerto |
|---|---|---|---|
| jurado_1 | ollama:qwen3.5:4b | 3 | 67% |
| jurado_2 | ollama:qwen3.5:4b | 3 | 67% |
| jurado_3 | ollama:qwen3.5:4b | 3 | 67% |
| jurado_4 | ollama:qwen3.5:4b | 3 | 67% |
| jurado_5 | ollama:qwen3.5:4b | 3 | 67% |
| jurado_6 | ollama:qwen3.5:4b | 3 | 67% |
| jurado_7 | ollama:qwen3.5:4b | 3 | 67% |
