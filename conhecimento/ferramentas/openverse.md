---
id: tool-openverse
titulo: Openverse
tipo: ferramenta
categoria: ferramentas
descricao: Busca de áudio/imagens licenciados
tags:
- ferramentas
ferramentas:
- Openverse
fontes:
- https://api.openverse.org/v1/
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias: []
projetos: []
testes:
- documentacao/openverse-live-test.json
- testes/test_adapters.py
limitacoes:
- Teste real somente de metadata de áudio; sem mídia baixada ou revisão da licença na origem.
- links externos podem quebrar
- metadata não substitui licença na origem
agente_responsavel: codex
---

# Openverse

Busca de áudio/imagens licenciados. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: consulta REST pública real de áudio passou em 2026-12-07; um resultado retornou título, origem e licença. Evidência em [teste ao vivo](../../documentacao/openverse-live-test.json). Mocks também exercitam o contrato; download, busca de imagens e direitos de uso continuam sem validação.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [Openverse](https://api.openverse.org/v1/).

Conexões: [[ferramentas/real-sfx]] · [[ferramentas/earshot]] · [[HOME]].
