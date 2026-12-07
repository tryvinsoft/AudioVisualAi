---
name: video-director
description: Desenvolve o briefing e a direção criativa de uma produção no AI Video Production Studio, ou retoma seu planejamento entre agentes.
---

Leia `STUDIO.md` na raiz do repositório e o estado da produção antes de decidir a próxima etapa. Execute os comandos a partir da raiz. Para retomar, use `python3 -m studio status projetos/NOME` e leia PROJECT.md, STATUS.md, TASKS.md, DECISIONS.md, HANDOFF.md, manifest.json, timeline.json, assets.json, CHANGELOG.md e approvals.json.

Antes de implementar técnicas, consulte a base compartilhada pelo procedimento de `shared-skills/knowledge-curator/SKILL.md`. Recupere apenas notas pertinentes, confira experimentos e erros anteriores e registre resultados úteis depois de testá-los.

Se a produção ainda não existe, registre a ideia sem substituir outra produção:

```bash
python3 -m studio init NOME --title "Título" --idea "Ideia fornecida pelo usuário"
```

Converta a ideia em um briefing com objetivo, público, plataforma, duração, formato, mensagem e emoção. Registre suposições como propostas. Pesquise referências verificáveis e registre URLs, data da consulta e o que foi observado; visualizações ou retenção desconhecidas permanecem desconhecidas.

Defina o gancho, a progressão emocional, a transformação e o encerramento. Explique por que cada cena precisa de movimento, enquadramento e som. Escolha técnica e ferramenta conforme controle artístico, recursos disponíveis, direitos e custo. Não trate modelos ou APIs apenas pesquisados como recursos funcionais.

Use `python3 -m studio plan projetos/NOME` para inspecionar o fluxo e os próximos entregáveis. Prepare roteiro, Story Bible e storyboard antes da produção definitiva. A aprovação pertence ao usuário e deve se referir à versão concreta do storyboard; nunca fabrique aprovações. Ao passar a etapa para outro agente, atualize os documentos criativos e registre um checkpoint com resumo e próxima ação.

Exemplo ao concluir o briefing em uma sessão Codex:

```bash
python3 -m studio checkpoint projetos/NOME --agent codex --stage briefing --summary "Briefing proposto; referências pendentes" --next "Pesquisar referências e desenvolver roteiro"
```

Em uma sessão Claude Code use `--agent claude`. Escolha a etapa pelos identificadores retornados por `plan`. O checkpoint atualiza o registro; o agente ainda precisa escrever decisões, atividades e documentos criativos. Trocar o campo `--agent` testa o formato de continuidade, mas não comprova que outro cliente foi executado.

Para produções de motion design, use `python3 -m studio motion-select --idea "Ideia recebida"` e revise o workflow sugerido e sua justificativa. Crie o projeto com `motion-init` e o template escolhido, em vez de reinicializar uma produção existente. As especializações editorial, e-commerce, software e produto 3D vivem nas skills correspondentes. A fonte editável comum permanece em timeline.json: cenas de motion usam `source: motion` e configuração `motion`. O preview não comprova acabamento profissional ou capacidade 3D que o adaptador ainda não tenha validado.
