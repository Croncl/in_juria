# Resumo da avaliação — 2026-12-03 17:06
Casos: 4 · Repetições: 1 · Preço de referência: 0.0 USD/1M tokens · Cenário dos jurados: A

| Modelo | Arquitetura | n | Acerto | Tokens/caso | Latência/caso (s) | Custo/caso (USD) | % revisão | Falhas formato | Citação correta | Erros |
|---|---|---|---|---|---|---|---|---|---|---|
| ollama:qwen3.5:9b-mtp-q8_0 | workflow | 4 | 100% | 1221 | 21.0 | 0.000000 | 0% | 0 | 50% | 0 |
| ollama:hf.co/unsloth/Qwen3.5-9B-GGUF:Q8_0 | workflow | 4 | 100% | 1232 | 26.2 | 0.000000 | 0% | 0 | 50% | 0 |
| ollama:gemma4:12b | workflow | 4 | 100% | 1214 | 15.7 | 0.000000 | 0% | 0 | 50% | 0 |
| ollama:hf.co/unsloth/gemma-4-12b-it-GGUF:Q4_K_M | workflow | 4 | 100% | 1222 | 23.4 | 0.000000 | 0% | 0 | 50% | 0 |

## Acerto por categoria

| Modelo | Arquitetura | prova_robusta | prova_fraca | excludente | limite |
|---|---|---|---|---|---|
| ollama:qwen3.5:9b-mtp-q8_0 | workflow | 100% | 100% | 100% | 100% |
| ollama:hf.co/unsloth/Qwen3.5-9B-GGUF:Q8_0 | workflow | 100% | 100% | 100% | 100% |
| ollama:gemma4:12b | workflow | 100% | 100% | 100% | 100% |
| ollama:hf.co/unsloth/gemma-4-12b-it-GGUF:Q4_K_M | workflow | 100% | 100% | 100% | 100% |
