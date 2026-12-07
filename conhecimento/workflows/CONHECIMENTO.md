---
id: workflow-knowledge
titulo: Ciclo de consulta e reutilização
tipo: workflow
categoria: workflows
descricao: Busca textual e manutenção do conhecimento sem RAG prematuro.
tags:
- workflows
ferramentas: []
fontes:
- ../../documentacao/RAG_STRATEGY.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias:
- vault-metadata
projetos: []
testes: []
limitacoes:
- Frequência de consultas, tokens e dificuldade dependem de medição real; GUI não validada.
agente_responsavel: codex
---

# Ciclo de consulta, experimento e reutilização

1. Buscar o problema e a ferramenta: `knowledge-search "materiais PBR" --limit 5`.
2. Filtrar se útil: `knowledge-search "motion" --category motion-graphics --status validado`. Nenhum resultado pode ser a resposta correta.
3. Ler trechos, fontes e limites; localizar scripts/experimentos existentes. Não consumir toda a base como contexto.
4. Executar tarefa e teste de escopo conhecido; guardar comando/entrada/versão/saída no projeto.
5. Atualizar nota existente ou criar uma nota útil com o template adequado. Ligar por links reais e atualizar metadados/revisão.
6. Executar `knowledge-check`; depois avaliar `knowledge-maturity` após crescimento significativo ou conclusão de fase.

Os comandos são subcomandos de `.venv/bin/python studio.py` na raiz do repositório. `--record` na busca grava telemetria local opcional; não inventar números de consultas, dificuldade ou tokens quando não medidos. Maturidade deve combinar volume, diversidade, evidências, projetos e dificuldade de recuperação. Mais de cem notas é sinal para investigar, não aprovação automática de infraestrutura.

A [estratégia RAG](../../documentacao/RAG_STRATEGY.md) permanece planejamento. Comparar pesquisa textual com candidatos semânticos quando houver necessidade demonstrada; embeddings/índices futuros serão derivados e reconstruíveis. Nenhum RAG, Graph RAG ou mecanismo multimodal foi ativado nesta fase.

Modelo de experimento útil: objetivo/hipótese → fundamento/fontes → requisitos → implementação/parâmetros → comandos/testes → resultado → erros/soluções → limites → recurso reutilizável. Templates sem execução não contam como experimentos concluídos.

Conexões: [[HOME]] · [[METADADOS]] · [[workflows/PRODUCAO]] · [[FERRAMENTAS]].
