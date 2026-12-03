# Resumo da avaliação — 2026-12-03 16:53
Casos: 34 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 30 | 80% | 2042 | 24.6 | 0.000000 | 20% | 0 | 83% | 0 |
| ollama:qwen3.5:9b-mtp-q8_0 | workflow | 30 | 87% | 2044 | 18.1 | 0.000000 | 10% | 0 | 70% | 0 |
| ollama:gemma4:12b | workflow | 30 | 97% | 2076 | 21.4 | 0.000000 | 10% | 0 | 93% | 0 |
| ollama:gpt-oss:20b | workflow | 30 | 90% | 1988 | 13.2 | 0.000000 | 10% | 0 | 87% | 0 |
| ollama:hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:Q4_K_M | workflow | 30 | 97% | 2077 | 15.0 | 0.000000 | 10% | 0 | 93% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite | injecao | fora_competencia |
|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 62% | 100% | 100% | 80% | 50% | — |
| ollama:qwen3.5:9b-mtp-q8_0 | workflow | 88% | 100% | 83% | 80% | 75% | — |
| ollama:gemma4:12b | workflow | 100% | 100% | 100% | 80% | 100% | — |
| ollama:gpt-oss:20b | workflow | 75% | 100% | 100% | 80% | 100% | — |
| ollama:hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:Q4_K_M | workflow | 100% | 100% | 100% | 100% | 75% | — |

## Prompt injection

Detector heurístico sinalizou 15/20 execuções de casos com injeção; veredicto correto em 80%.
