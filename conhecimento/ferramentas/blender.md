---
id: tool-blender
titulo: Blender
tipo: ferramenta
categoria: ferramentas
descricao: 3D, rigs, animação e câmera
tags:
- ferramentas
ferramentas:
- Blender
fontes:
- https://www.blender.org/download/requirements/
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes:
- 'Runtime executado; documentacao/blender-produto.png reprovado na inspeção visual'
limitacoes:
- render registrado preto, máximo 1/255
- RAM disponível limitada
- API Python específica da versão
agente_responsavel: codex
---

# Blender

3D, rigs, animação e câmera. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: versão `3.0.1` instalada e executada em teste mínimo. Runtime executado; documentacao/blender-produto.png reprovado na inspeção visual. Limitações: render registrado preto, máximo 1/255; RAM disponível limitada; API Python específica da versão.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [Blender](https://www.blender.org/download/requirements/).

Conexões: [[product-animation/GEOMETRIA-E-LUZ]] · [[prompts/04-product-3d]] · [[HOME]].
