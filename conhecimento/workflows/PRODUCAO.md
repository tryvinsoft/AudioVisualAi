---
id: workflow-universal
titulo: Conhecimento durante a produção
tipo: workflow
categoria: workflows
descricao: Ponte entre decisões do Vault e pipeline/timeline operacionais.
tags:
- workflows
ferramentas: []
fontes:
- ../../workflows/universal.json
- ../../schemas/timeline.schema.json
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias:
- vault-metadata
projetos: []
testes: []
limitacoes:
- Revisão no aplicativo Obsidian não realizada neste ambiente.
agente_responsavel: codex
---

# Conhecimento durante a produção

O Vault fundamenta decisões; a produção mantém arquivos operacionais em `projetos/<slug>/`. Ler estado/handoff antes de agir e selecionar workflow pelo objetivo real. Este documento é uma ponte para [pipeline universal](../../workflows/universal.json) e [workflows de motion](../../workflows/motion-graphics/README.md), que continuam canônicos.

Fluxo: briefing → pesquisa → direção → história/Story Bible → roteiro → storyboard/animatic → aprovação atual → recursos/voz → animação/câmera → áudio/legendas → timeline → edição → preview → QC → exportação. Os estágios criativos não são executados automaticamente por uma lista de etapas.

O [[canvas/producao.canvas|Canvas]] organiza relações de narrativa, referências, arte e câmera. Ele não executa produção, não registra aprovação e não substitui a timeline JSON. Cenas/eventos têm frames inteiros e fim exclusivo. O [schema da timeline](../../schemas/timeline.schema.json) e os adaptadores definem o subconjunto realmente executável.

Antes de cada técnica, pesquisar o Vault e conferir status/testes/limites. Depois de executar, registrar parâmetros e resultado na produção, atualizar a nota reutilizável e fazer checkpoint. Assets, voz e fontes privadas ficam fora do Git conforme regras do estúdio.

Conexões: [[HOME]] · [[workflows/CONHECIMENTO]] · [[direcao-de-arte/SISTEMAS-VISUAIS]] · [[motion-design/TECNICAS]] · [[product-animation/GEOMETRIA-E-LUZ]].
