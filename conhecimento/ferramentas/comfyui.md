---
id: tool-comfyui
titulo: ComfyUI
tipo: ferramenta
categoria: ferramentas
descricao: Servidor de workflows generativos
tags:
- ferramentas
ferramentas:
- ComfyUI
fontes:
- https://docs.comfy.org/installation/manual_install
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes:
- 'Job EmptyImage/SaveImage 320x180; documentacao/comfyui-palette-test.json'
limitacoes:
- perfil CPU
- sem modelo generativo
- disco e VRAM 4GB limitam pesos
agente_responsavel: codex
---

# ComfyUI

Servidor de workflows generativos. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: versão `0.3.26` instalada e executada em teste mínimo. Job EmptyImage/SaveImage 320x180; documentacao/comfyui-palette-test.json. Limitações: perfil CPU; sem modelo generativo; disco e VRAM 4GB limitam pesos.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [ComfyUI](https://docs.comfy.org/installation/manual_install).

Conexões: [[ferramentas/open-higgsfield-skills]] · [[ferramentas/flux]] · [[ferramentas/ltx]] · [[HOME]].
