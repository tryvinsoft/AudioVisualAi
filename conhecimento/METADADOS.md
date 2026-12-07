---
id: vault-metadata
titulo: Contrato das notas
tipo: decisao-tecnica
categoria: boas-praticas
descricao: Schema e critérios de promoção do conhecimento.
tags:
- boas-praticas
ferramentas: []
fontes:
- https://help.obsidian.md/Editing+and+formatting/Properties
- https://help.obsidian.md/Plugins/Templates
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes: []
limitacoes:
- Status depende de evidência e escopo; quantidade de notas não comprova maturidade.
agente_responsavel: codex
---

# Contrato das notas

Cada nota real mantém YAML no topo com IDs estáveis, campos atômicos e listas simples. Caminhos podem mudar; IDs não devem ser reutilizados. Links de navegação são `[[pasta/NOTA]]`, relativos à raiz do Vault, e alimentam backlinks/Graph. Documentos canônicos fora do Vault usam links Markdown relativos; não criar Vaults ou cópias por agente.

| Propriedade | Tipo e uso |
| --- | --- |
| `id` | String única kebab-case; não derivar novamente ao renomear |
| `titulo`, `tipo`, `categoria`, `descricao` | Strings curtas; categoria é slug estável |
| `tags`, `ferramentas`, `fontes` | Listas de strings; fontes são URLs ou caminhos verificáveis |
| `criado_em`, `ultima_revisao` | Strings ISO `YYYY-MM-DD` entre aspas |
| `versao` | String de versão do conhecimento, não do software citado |
| `status` | `planejado`, `experimental`, `testado`, `validado`, `desatualizado` |
| `dependencias` | Lista de IDs de notas existentes |
| `projetos` | Lista de caminhos de produções relacionadas no repositório |
| `testes` | Lista de comandos/evidências reais; vazio quando nada foi executado |
| `limitacoes` | Lista de incertezas e fronteiras do resultado |
| `agente_responsavel` | Autor/revisor responsável pela alteração atual |

Notas de edição podem ter também as listas opcionais `folhas`, `efeitos`, `identidades`, `skills` e `workflows`, com os IDs usados no repositório. Elas alimentam filtros do Bases e relações de uma recuperação futura; omita as que não se aplicam.

Estruturas profundamente aninhadas ficam no corpo ou no JSON operacional, porque o editor de Properties não as exibe integralmente. Templates nativos usam variáveis entre aspas para preservar YAML. A documentação oficial descreve [Properties](https://help.obsidian.md/Editing+and+formatting/Properties) e [Templates](https://help.obsidian.md/Plugins/Templates).

Para usar um dos onze templates em `templates/`, inserir numa nova nota, substituir `preencher-id-unico`, categoria, descrição, autor e datas, preencher conteúdo útil e remover instruções não aplicáveis. Começar em `planejado`; nenhum resultado é criado pela inserção. A pasta templates é excluída do inventário/busca de conhecimento para não contaminar maturidade com esqueletos.

Promoção de status exige escopo: `testado` tem comando/entrada/versão/saída; `validado` inclui revisão dos resultados, limites e possibilidade de reprodução. Pesquisa documental pode confirmar uma API, mas não comprova integração local. Análise numérica de áudio não significa ter ouvido a trilha. Hipótese é identificada no corpo e permanece experimental. Conteúdo antigo é revisado e marcado desatualizado se o contrato mudar; preservar fonte e motivo.

Antes de criar uma nota, buscar termos, ferramenta e problema. Atualizar a nota existente se o resultado responde ao mesmo problema; criar nova quando houver objetivo reutilizável distinto. Relacionar por links reais e atualizar HOME quando surgir categoria nova. Não duplicar `documentacao/INTEGRACOES.md`, o prompt original ou o estado de uma produção dentro do Vault.

Conexões: [[HOME]] · [[workflows/CONHECIMENTO]] · [[FERRAMENTAS]] · [[PROMPTS]].
