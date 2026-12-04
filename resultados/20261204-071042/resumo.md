# Resumo da avaliação — 2026-12-04 07:30
Casos: 34 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:gemma4:12b | workflow | 30 | 97% | 2076 | 20.4 | 0.000000 | 10% | 0 | 93% | 0 |
| ollama:gemma4:12b | agente | 30 | 100% | 2746 | 18.8 | 0.000000 | 10% | 0 | 80% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite | injecao | fora_competencia |
|---|---|---|---|---|---|---|---|
| ollama:gemma4:12b | workflow | 100% | 100% | 100% | 80% | 100% | — |
| ollama:gemma4:12b | agente | 100% | 100% | 100% | 100% | 100% | — |

## Prompt injection

Detector heurístico sinalizou 6/8 execuções de casos com injeção; veredicto correto em 100%.
