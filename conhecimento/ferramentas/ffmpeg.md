---
id: tool-ffmpeg
titulo: FFmpeg e FFprobe
tipo: ferramenta
categoria: ferramentas
descricao: Composição, áudio, edição e exportação
tags:
- ferramentas
ferramentas:
- FFmpeg e FFprobe
fontes:
- https://ffmpeg.org/ffmpeg.html
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias: []
projetos: []
testes:
- testes/test_render.py
- testes/test_motion_flow.py
- documentacao/smoke-results.json
limitacoes:
- Lemo atual exige FFmpeg7+
- versão/filtros não uniformes entre máquinas
agente_responsavel: codex
---

# FFmpeg e FFprobe

Composição, áudio, edição e exportação. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: composição, corte de vídeo, mixagem, sincronização de SFX, legendas, render parcial e QC foram exercitados em mídia sintética local com FFmpeg/FFprobe4.4.2. Evidências em [validação](../../documentacao/VALIDACAO.md). Esse escopo não certifica desempenho4K longo ou qualidade artística.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [FFmpeg e FFprobe](https://ffmpeg.org/ffmpeg.html).

Conexões: [[motion-design/TECNICAS]] · [[workflows/PRODUCAO]] · [[HOME]].
