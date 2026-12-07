---
id: tool-whisper
titulo: Whisper
tipo: ferramenta
categoria: ferramentas
descricao: Transcrição local e legendas
tags:
- ferramentas
ferramentas:
- Whisper
fontes:
- https://github.com/openai/whisper
- ../../documentacao/INTEGRACOES.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes:
- Consulta documental oficial e inventário do manifesto; nenhum teste adicional é alegado nesta nota.
limitacoes:
- CPU pode ser lento
- download torch/modelo pode exceder margem atual
- timestamps precisam revisão
agente_responsavel: codex
---

# Whisper

Transcrição local e legendas. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: Pesquisa documental realizada; instalação/execução de serviço ou modelo real ainda não validada neste ambiente. Versão/release documental: `Versão/revisão ainda não fixada no ambiente.`. Limitações relevantes: CPU pode ser lento; download torch/modelo pode exceder margem atual; timestamps precisam revisão.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [Whisper](https://github.com/openai/whisper).

Conexões: [[ferramentas/ffmpeg]] · [[ferramentas/fish-audio]] · [[HOME]].
