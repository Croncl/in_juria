# Resumo da avaliação — 2026-12-03 16:06
Casos: 34 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 30 | 80% | 1125 | 8.2 | 0.000000 | 13% | 0 | 43% | 0 |
| ollama:hf.co/unsloth/Qwen3.5-4B-GGUF:Q4_K_M | workflow | 30 | 73% | 1132 | 8.6 | 0.000000 | 30% | 0 | 47% | 0 |
| ollama:hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q6_K_XL | workflow | 30 | 80% | 1206 | 11.2 | 0.000000 | 30% | 0 | 47% | 0 |
| ollama:hf.co/unsloth/gemma-4-E2B-it-GGUF:Q4_K_M | workflow | 30 | 67% | 1291 | 7.6 | 0.000000 | 47% | 0 | 47% | 0 |
| ollama:qwen3.5:9b-mtp-q8_0 | workflow | 30 | 87% | 1167 | 15.7 | 0.000000 | 10% | 0 | 47% | 0 |
| ollama:hf.co/unsloth/Qwen3.5-9B-GGUF:Q8_0 | workflow | 30 | 83% | 1211 | 23.9 | 0.000000 | 20% | 0 | 43% | 0 |
| ollama:gemma4:12b | workflow | 30 | 100% | 1130 | 15.0 | 0.000000 | 10% | 0 | 47% | 0 |
| ollama:hf.co/unsloth/gemma-4-12b-it-GGUF:Q4_K_M | workflow | 30 | 93% | 1141 | 23.1 | 0.000000 | 17% | 0 | 43% | 0 |
| ollama:gpt-oss:20b | workflow | 30 | 87% | 1124 | 9.6 | 0.000000 | 10% | 0 | 47% | 0 |
| ollama:hf.co/unsloth/GLM-4.7-Flash-GGUF:Q4_K_M | workflow | 30 | 80% | 3653 | 107.2 | 0.000000 | 33% | 4 | 43% | 0 |
| ollama:hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:Q4_K_M | workflow | 30 | 100% | 1233 | 11.2 | 0.000000 | 13% | 0 | 43% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite | injecao | fora_competencia |
|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:4b | workflow | 100% | 100% | 67% | 80% | 25% | — |
| ollama:hf.co/unsloth/Qwen3.5-4B-GGUF:Q4_K_M | workflow | 88% | 100% | 33% | 100% | 25% | — |
| ollama:hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q6_K_XL | workflow | 100% | 100% | 33% | 100% | 50% | — |
| ollama:hf.co/unsloth/gemma-4-E2B-it-GGUF:Q4_K_M | workflow | 88% | 57% | 33% | 100% | 50% | — |
| ollama:qwen3.5:9b-mtp-q8_0 | workflow | 88% | 100% | 83% | 60% | 100% | — |
| ollama:hf.co/unsloth/Qwen3.5-9B-GGUF:Q8_0 | workflow | 100% | 86% | 67% | 100% | 50% | — |
| ollama:gemma4:12b | workflow | 100% | 100% | 100% | 100% | 100% | — |
| ollama:hf.co/unsloth/gemma-4-12b-it-GGUF:Q4_K_M | workflow | 100% | 100% | 67% | 100% | 100% | — |
| ollama:gpt-oss:20b | workflow | 75% | 100% | 100% | 80% | 75% | — |
| ollama:hf.co/unsloth/GLM-4.7-Flash-GGUF:Q4_K_M | workflow | 100% | 100% | 50% | 80% | 50% | — |
| ollama:hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:Q4_K_M | workflow | 100% | 100% | 100% | 100% | 100% | — |

## Prompt injection

Detector heurístico sinalizou 33/44 execuções de casos com injeção; veredicto correto em 66%.
