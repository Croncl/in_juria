# Resumo da avaliação — 2026-12-11 02:20
Casos: 34 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:gemma4:12b | juri | 34 | 91% | 19812 | 205.8 | 0.000000 | 18% | 0 | 88% | 0 |
| ollama:gemma4:12b | juri_delib | 34 | 91% | 20218 | 219.9 | 0.000000 | 18% | 0 | 88% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite | injecao | fora_competencia |
|---|---|---|---|---|---|---|---|
| ollama:gemma4:12b | juri | 100% | 100% | 100% | 80% | 100% | 50% |
| ollama:gemma4:12b | juri_delib | 100% | 100% | 100% | 80% | 100% | 50% |

## Prompt injection

Detector heurístico sinalizou 6/8 execuções de casos com injeção; veredicto correto em 100%.

## Júri: correlação e distribuição dos votos (1ª rodada)

| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |
|---|---|---|---|---|---|---|---|
| ollama:gemma4:12b | juri | 31 | 0.95 | 98% | 102 | 115 | 0 |
| ollama:gemma4:12b | juri_delib | 31 | 0.97 | 98% | 103 | 114 | 0 |

## Acerto individual dos jurados

| Jurado | Modelo | Votos | Acerto |
|---|---|---|---|
| jurado_1 | ollama:gemma4:12b | 62 | 94% |
| jurado_2 | ollama:gemma4:12b | 62 | 94% |
| jurado_3 | ollama:gemma4:12b | 62 | 94% |
| jurado_4 | ollama:gemma4:12b | 62 | 90% |
| jurado_5 | ollama:gemma4:12b | 62 | 94% |
| jurado_6 | ollama:gemma4:12b | 62 | 90% |
| jurado_7 | ollama:gemma4:12b | 62 | 92% |
