# Resumo da avaliação — 2026-12-11 12:10
Casos: 12 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: B

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | juri | 12 | 83% | 21665 | 109.9 | 0.000000 | 83% | 0 | 83% | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | juri_delib | 12 | 92% | 25046 | 110.5 | 0.000000 | 83% | 0 | 83% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite | injecao | fora_competencia |
|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | juri | 100% | 100% | 50% | 100% | 50% | 100% |
| modelscope:Qwen/Qwen4-35B-A3B | juri_delib | 100% | 100% | 100% | 100% | 50% | 100% |

## Prompt injection

Detector heurístico sinalizou 4/4 execuções de casos com injeção; veredicto correto em 50%.

## Júri: correlação e distribuição dos votos (1ª rodada)

| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |
|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | juri | 9 | 1.00 | 100% | 28 | 19 | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | juri_delib | 9 | 0.62 | 81% | 28 | 21 | 1 |

## Acerto individual dos jurados

| Jurado | Modelo | Votos | Acerto |
|---|---|---|---|
| jurado_1 | modelscope:Qwen/Qwen4-35B-A3B | 19 | 89% |
| jurado_2 | gemini:gemma-4-26b-a4b-it | 11 | 100% |
| jurado_3 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 100% |
| jurado_4 | gemini:gemma-4-26b-a4b-it | 8 | 100% |
| jurado_5 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 89% |
| jurado_6 | gemini:gemma-4-26b-a4b-it | 4 | 100% |
| jurado_7 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 89% |
