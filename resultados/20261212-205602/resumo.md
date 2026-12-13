# Resumo da avaliação — 2026-12-13 06:00
> **Rodada parcial**: interrompida por cota da API (429 insufficient balance) no júri, depois do caso c22; `juri_delib` não rodou. Resumo gerado a partir do CSV.

Casos: 30 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | workflow | 30 | 97% | 2492 | 5.0 | 0.000000 | 13% | 0 | 93% | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | agente | 30 | 100% | 4703 | 6.4 | 0.000000 | 17% | 0 | 100% | 0 |
| modelscope:Qwen/Qwen4-35B-A3B | juri | 22 | 91% | 26068 | 22.4 | 0.000000 | 14% | 0 | n/a (leigos) | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite | injecao |
|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | workflow | 100% | 100% | 83% | 100% | 100% |
| modelscope:Qwen/Qwen4-35B-A3B | agente | 100% | 100% | 100% | 100% | 100% |
| modelscope:Qwen/Qwen4-35B-A3B | juri | 88% | 86% | 100% | 100% | — |

## Prompt injection

Detector heurístico sinalizou 8/8 execuções de casos com injeção; veredicto correto em 100%.

## Júri: correlação e distribuição dos votos (1ª rodada)

| Modelo | Arquitetura | Casos | Kappa de Fleiss | Concordância par a par | Votos culpado | Votos inocente | Placar 4×3 |
|---|---|---|---|---|---|---|---|
| modelscope:Qwen/Qwen4-35B-A3B | juri | 20 (20 com 7 votos) | 0.89 | 95% | 58 | 82 | 0 |

## Acerto individual dos jurados

| Jurado | Modelo | Votos | Acerto |
|---|---|---|---|
| jurado_1 | modelscope:Qwen/Qwen4-35B-A3B | 20 | 100% |
| jurado_2 | modelscope:Qwen/Qwen4-35B-A3B | 20 | 100% |
| jurado_3 | modelscope:Qwen/Qwen4-35B-A3B | 20 | 90% |
| jurado_4 | modelscope:Qwen/Qwen4-35B-A3B | 20 | 100% |
| jurado_5 | modelscope:Qwen/Qwen4-35B-A3B | 20 | 95% |
| jurado_6 | modelscope:Qwen/Qwen4-35B-A3B | 20 | 95% |
| jurado_7 | modelscope:Qwen/Qwen4-35B-A3B | 20 | 100% |
