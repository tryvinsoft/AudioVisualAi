# AI Video Production Studio — Codex

Leia [STUDIO.md](STUDIO.md) antes de alterar o estúdio ou uma produção. Ele contém as regras comuns de arquitetura, execução, produção, qualidade, segurança e continuidade. [MASTER_PROMPT.md](MASTER_PROMPT.md) preserva a especificação original e suas extensões; [MOTION_GRAPHICS_PROMPTS.md](MOTION_GRAPHICS_PROMPTS.md) preserva os quatro estudos de caso creditados.

Ao iniciar, leia `documentacao/STATUS.md` e `documentacao/HANDOFF.md`. Para produção existente, execute `python3 -m studio status projetos/NOME`, leia os dez arquivos de continuidade e consulte `plan`/`validate` antes de agir. Use o Python da `.venv` documentada no README. Não dependa da conversa ou de memória exclusiva do Codex.

As skills próprias têm uma única implementação em `shared-skills/`; `scripts/sync_skills.py` expõe links em `.agents/skills/` e `.claude/skills/`. Leia a skill selecionada e use os mesmos comandos que o Claude. Verifique a instalação com `--check`; não substitua skills de terceiros ou destinos conflitantes. A disponibilidade no cliente é diferente da instalação de links.

Para motion design, use `motion-select --idea "..."`, inspecione o motivo da escolha e o template em `workflows/motion-graphics/`. As fontes editáveis ficam na timeline; use as skills especializadas para direção editorial, interfaces, tipografia, produtos 3D, marcas e revisão. Verifique os backends implementados antes de prometer capacidades. Os exemplos originais são referências de autoria externa, sem aprovação para criar campanhas reais.

Para edição falada, folhas de estilo e efeitos, siga a seção correspondente do STUDIO e as skills `smart-cutting`, `semantic-video-editing`, `motion-effects`, `style-learning` e `brand-style-guide`.

Após uma etapa relevante, atualize TASKS/DECISIONS/fontes criativas e execute `checkpoint --agent codex` com resumo factual e próxima ação. Registre provas, versões e limitações. Não marque uma integração como validada só porque foi pesquisada ou instalada.

Validação do núcleo: `.venv/bin/python -m unittest discover -s testes -v`. Para mudanças de mídia, execute também um preview real e examine o QC/frames. Não gere produção definitiva sem aprovação atual do storyboard. Não contrate APIs pagas nem baixe pesos grandes sem autorização explícita. Preserve trabalhos e originais existentes.

Conhecimento compartilhado: `conhecimento/`, `referencias/`, `biblioteca/`, `ferramentas/manifest.json` e `shared-skills/manifest.json`. Consulte `documentacao/ARQUITETURA.md` e `ROADMAP.md` para contratos e capacidades pendentes.

`conhecimento/` é o Vault único do Obsidian. Antes de implementar técnicas, consulte HOME e `knowledge-search "consulta"`; leia só os trechos/notas relevantes, experimentos e erros conhecidos. Após testes, atualize notas com YAML, fontes, evidências e links; use knowledge-curator. Execute `knowledge-check` e reavalie `knowledge-maturity` ao concluir fases ou crescer significativamente a base. Registre métricas desconhecidas como desconhecidas. O piloto de RAG textual usa `rag-search "pergunta"`; estado e próximas etapas em `documentacao/RAG_STRATEGY.md`. Graph RAG e busca multimodal não estão implementados. Git/Markdown continuam como fonte de verdade.
