# Teste de conexão por API (11/12/2026): não é rodada de avaliação

- Objetivo: conferir se as arquiteturas 1 e 2 funcionam por API (`gemini:gemma-4-26b-a4b-it`), em
  2 casos (c01, c09). 1 repetição.
- Workflow: 2/2 acertos. O c09 levou 4,8 s. O c01 levou 60 s por causa de esperas/tentativas
  (503 intermitente do Gemini).
- Agente: o c01 falhou com `GraphRecursionError`: com esse modelo o agente faz mais buscas e
  estoura `MAX_PASSOS = 10`. O teste foi **interrompido** aí, sem rodar o agente no c09.
  Correção pendente (T10 em `docs/TAREFAS.md`).
