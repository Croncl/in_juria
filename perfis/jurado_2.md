---
# Ficha do jurado 2 (campos usados pelo código). Documentação completa: docs/FICHAS_JURADOS.md
numero: 2
porta: 8002
card:                         # A. Identidade (Agent Card público)
  name: jurado-2             # [ ]
  description: "[ ]"          # uma frase pública; NÃO revele o prompt
  version: 0.1.0
  streaming: false
modelos:                      # C. Modelo deste jurado por cenário (vazio = modelo_padrao)
  A:                          # [ ]
  B:                          # [ ] ex.: ollama:hf.co/unsloth/gemma-4-E2B-it-GGUF:Q4_K_M
  C:                          # [ ]
geracao: {}                   # [ ] só se diferir do padrão, ex.: {temperatura: 0.3, top_p: 0.9, seed: 7}
skill: jurado_2              # E. Skill própria: skills/jurado_2/SKILL.md
ferramentas: [buscar_fontes]  # F. Ferramentas (somente leitura, via MCP)
---
## B. Perfil humano
- Nome fictício: [ ]
- Idade: [ ]
- Profissão: [ ]
- Escolaridade: [ ]
- Origem / contexto social: [ ]
- Valores e visão de mundo: [ ]
- Experiências relevantes: [ ]
- Vieses ou tendências declaradas: [ ]
- Estilo de raciocínio: [ ]
- Estilo de comunicação: [ ]

## D. Prompt de sistema
- Perfil ("Você é..."): [ ]
- Papel no júri: [ ]
- Como avaliar as provas: [ ]
- Critério de decisão: [ ]
- Formato obrigatório da resposta: [ ]
- O que não deve fazer: [ ]
- Adaptações do prompt para modelo pequeno: [ ]
