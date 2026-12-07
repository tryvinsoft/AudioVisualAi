# AI Video Production Studio — Claude Code

@STUDIO.md

Leia `documentacao/STATUS.md` e `documentacao/HANDOFF.md` ao iniciar. A especificação preservada está em `MASTER_PROMPT.md`; os estudos creditados em `MOTION_GRAPHICS_PROMPTS.md`. Para uma produção existente, execute `python3 -m studio status projetos/NOME`, leia todos os documentos de continuidade e consulte `validate`/`plan`.

Use as skills compartilhadas expostas em `.claude/skills/` (invocação `/nome-da-skill`). `shared-skills/` é a fonte única também usada pelo Codex. Não replique scripts ou instruções operacionais nas configurações do Claude. A memória automática do Claude pode auxiliar, mas informações necessárias à continuidade pertencem ao repositório.

Para motion design, selecione via `motion-select --idea "..."`, consulte `workflows/motion-graphics/` e use as skills especializadas. As fontes editáveis são registradas na timeline. Adapte referências com autoria e direitos preservados, conferindo os backends realmente executáveis.

Para edição falada, folhas de estilo e efeitos, siga a seção correspondente do STUDIO e use `/smart-cutting`, `/semantic-video-editing`, `/motion-effects`, `/style-learning` e `/brand-style-guide`.

Após uma etapa, atualize os documentos criativos, tarefas e decisões e execute `checkpoint --agent claude`. Preserve a aprovação humana como evidência explícita vinculada aos artefatos. O comando não autoriza inventar aprovações.

Use o ambiente e os testes do README. Não instale modelos grandes nem faça chamadas pagas sem autorização. Não considere descoberta de skill ou produção de voz validada sem teste real. Os mesmos critérios de qualidade e limites de recursos do STUDIO aplicam-se a ambos os agentes.

O Vault compartilhado é `conhecimento/`, consultado via HOME e `knowledge-search` antes de desenvolver técnicas. Recupere apenas notas/trechos relevantes, incluindo experimentos e erros conhecidos. Após testes, registre YAML, fontes, parâmetros, resultados e links; use `/knowledge-curator`. Execute `knowledge-check` e `knowledge-maturity` a cada fase ou crescimento significativo. Obsidian é a interface humana, Markdown/Git são a fonte de verdade. O piloto de RAG textual usa `rag-search`; estado e próximas etapas em `documentacao/RAG_STRATEGY.md`. Graph RAG e busca multimodal não estão implementados.
