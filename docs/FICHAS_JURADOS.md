# FICHAS DOS 7 JURADOS (AGENTES A2A) — TRIBUNAL DO JÚRI

> Documento de projeto preenchido pelo grupo. Os campos usados pelo código ficam em
> `config/juri.yaml` (configuração comum) e em `perfis/jurado_N.md` + `skills/jurado_N/SKILL.md`
> (ficha de cada jurado). Mantenha os três em sincronia.

## 1. CONFIGURAÇÃO COMUM (compartilhada pelos 7)

| Campo | Valor |
|---|---|
| Servidor de inferência | [ ] |
| Formato de saída esperado | [ ] |
| Regras gerais do júri | `config/juri.yaml`: `regras_gerais` (3 arquiteturas) e `regras_jurados` (só os 7 jurados) |
| Protocolo | A2A · JSON-RPC · SendMessage |
| Modelo padrão (cenário A: modelo único) | [ ] |
| Parâmetros padrão de geração | temperatura: [ ] · top_p: [ ] · seed: [ ] |

---

## 2. CENÁRIOS DE MODELO A SEREM AVALIADOS

| Cenário | Descrição | Modelos usados | Hipótese a testar |
|---|---|---|---|
| A. Homogêneo | Os 7 jurados usam o mesmo modelo | [ ] | Linha de base: diversidade só por perfil e skill |
| B. Heterogêneo com modelos pequenos separados | Cada jurado usa um modelo pequeno diferente (ou pares/grupos de modelos) | [ ] | Modelos distintos reduzem a correlação entre votos |
| C. Misto (opcional) | Parte dos jurados com modelo grande, parte com modelos pequenos | [ ] | Efeito do tamanho e da diversidade combinados |

---

## 3. FICHA INDIVIDUAL (repetida para cada jurado)

### JURADO Nº [1 a 7]

**A. Identidade (Agent Card público)**
- name: [ ]
- description: [ ]
- version: [ ]
- url / endpoint: http://localhost:[porta]
- Card em: /.well-known/agent-card.json
- capabilities (streaming): [ ]
- defaultInputModes / defaultOutputModes: [ ]

**B. Perfil humano**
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

**C. Modelo deste jurado**
- Modelo no cenário A (homogêneo): [ ]
- Modelo no cenário B (pequeno separado): [ ]
- Modelo no cenário C (misto): [ ]
- Família / fabricante: [ ]
- Tamanho (nº de parâmetros): [ ]
- Quantização: [ ]
- Memória / VRAM necessária: [ ]
- Tamanho do contexto (tokens): [ ]
- Parâmetros próprios de geração (se diferirem do padrão): temperatura [ ] · top_p [ ] · seed [ ]
- Idioma / desempenho em português: [ ]

**D. Prompt de sistema** (só o que é próprio deste jurado)
- Perfil ("Você é..."): [ ]

> Papel no júri, critério de decisão (dúvida razoável), regras de imparcialidade e formato da
> resposta são **iguais para os 7** e ficam em `config/juri.yaml` (`regras_gerais` +
> `regras_jurados`). O formato é imposto pelo esquema `Voto` (`schema.py`). Não repita aqui.

**E. Skill (única, própria deste agente)**
- id: [ ]
- name: [ ]
- description: [ ]
- tags: [ ]
- examples: [ ]
- Como avaliar (método próprio de analisar as provas): [ ]
- Cuidados (o que este jurado, em particular, deve evitar): [ ]
- resumo_curto (versão curta, reservada para modelos pequenos; não vai ao prompt): [ ]

**F. Ferramentas (se houver)**
- Ferramenta: [ ] → Finalidade: [ ]

**G. Operação**
- Processo / script: [ ]
- Porta: [ ]
- Logs: [ ]

**H. Métricas de avaliação do jurado**
- Taxa de respostas no formato válido (JSON correto): [ ]
- Aderência ao perfil (mantém o personagem): [ ]
- Qualidade da justificativa: [ ]
- Latência média por voto: [ ]
- Consumo de memória: [ ]
- Consistência (mesmo caso, várias execuções): [ ]
- Voto emitido por caso: [ ]

---

## 4. QUADRO-RESUMO COMPARATIVO

| Nº | Nome | Profissão | Perfil / tendência | Skill | Porta | Modelo (cenário A) | Modelo (cenário B) | Tamanho | Latência |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | 8001 | | | | |
| 2 | | | | | 8002 | | | | |
| 3 | | | | | 8003 | | | | |
| 4 | | | | | 8004 | | | | |
| 5 | | | | | 8005 | | | | |
| 6 | | | | | 8006 | | | | |
| 7 | | | | | 8007 | | | | |

---

## 5. PROTOCOLO DE AVALIAÇÃO DOS MODELOS PEQUENOS

- Casos de teste usados (mesmos para todos os cenários): [ ]
- Número de repetições por caso: [ ]
- Métrica de correlação entre votos (ex.: concordância par a par, kappa de Fleiss): [ ]
- Distribuição dos votos (condenar / absolver) por cenário: [ ]
- Veredito final do júri por cenário (regra: maioria simples, unanimidade, 4x3...): [ ]
- Comparação de custo: tempo total, memória e energia por cenário: [ ]
- Critérios de escolha do melhor modelo por jurado: [ ]
- Riscos e limitações observados (alucinação, perda de perfil, formato quebrado): [ ]

---

## 6. OBSERVAÇÕES PARA A APRESENTAÇÃO
- Agente ≠ modelo: agente = modelo + perfil + skills/ferramentas + Agent Card + endpoint.
- No cenário A, a diversidade vem só do perfil e da skill.
- Limitação registrada: o mesmo modelo deixa os votos mais correlacionados.
- No cenário B, cada jurado roda um modelo pequeno distinto, o que mede se a heterogeneidade reduz a correlação e a custo de qualidade e latência.
- O orquestrador enxerga apenas o Agent Card e o endereço; o modelo de cada jurado fica opaco para ele, então trocar modelos não exige mudar o protocolo.
