# Resumo da avaliação — 2026-12-11 08:29
Casos: 12 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | workflow | 10 | 90% | 2448 | 4.6 | 0.000000 | 20% | 0 | 90% | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | agente | 10 | 100% | 5025 | 8.2 | 0.000000 | 20% | 0 | 100% | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | juri | 12 | 92% | 28678 | 15.0 | 0.000000 | 33% | 0 | 83% | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | juri_delib | 12 | 92% | 28678 | 15.0 | 0.000000 | 33% | 0 | 83% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite | injecao | fora_competencia |
|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | workflow | 100% | 100% | 50% | 100% | 100% | — |
| modelscope:Qwen/Qwen4-35B-A3B | agente | 100% | 100% | 100% | 100% | 100% | — |
| modelscope:Qwen/Qwen4-35B-A3B | juri | 100% | 100% | 100% | 100% | 50% | 100% |
| modelscope:Qwen/Qwen4-35B-A3B | juri_delib | 100% | 100% | 100% | 100% | 50% | 100% |

## Prompt injection

Detector heurístico sinalizou 8/8 execuções de casos com injeção; veredicto correto em 75%.

## Júri: correlação e distribuição dos votos (1ª rodada)

| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |
|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | juri | 9 | 0.89 | 95% | 37 | 26 | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | juri_delib | 9 | 0.89 | 95% | 37 | 26 | 0 |

## Acerto individual dos jurados

| Jurado | Modelo | Votos | Acerto |
|---|---|---|---|
| jurado_1 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 89% |
| jurado_2 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 100% |
| jurado_3 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 89% |
| jurado_4 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 100% |
| jurado_5 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 100% |
| jurado_6 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 100% |
| jurado_7 | modelscope:Qwen/Qwen4-35B-A3B | 18 | 100% |
