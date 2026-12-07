---
id: tool-yt-dlp
titulo: yt-dlp
tipo: ferramenta
categoria: ferramentas
descricao: Metadados e obtenção autorizada de referências
tags:
- ferramentas
ferramentas:
- yt-dlp
fontes:
- https://github.com/yt-dlp/yt-dlp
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
- versão instalada antiga
- Python3.10 não atende upstream atual
- nenhum extractor remoto validado
agente_responsavel: codex
---

# yt-dlp

Metadados e obtenção autorizada de referências. Esta nota é uma ponte de navegação do Vault; requisitos, instalação, comandos/API, custos, licenças, alternativas e testes ficam na [ficha canônica de integrações](../../documentacao/INTEGRACOES.md) e no [manifesto executável/inventário](../../ferramentas/manifest.json). Corrigir a ficha canônica antes de atualizar esta síntese, evitando manuais divergentes.

Estado observado: Binário antigo presente. Nenhum extractor remoto foi validado; a atualização atual requer runtime isolado compatível. Versão/release documental: `2022.04.08`. Limitações relevantes: versão instalada antiga; Python3.10 não atende upstream atual; nenhum extractor remoto validado.

Antes de usar: ler a ficha, consultar `doctor`, verificar versão/licença, insumos autorizados e orçamento quando houver API. Registrar comando real, artefato e QC no projeto. A presença desta nota não certifica integração.

Fonte oficial: [yt-dlp](https://github.com/yt-dlp/yt-dlp).

Conexões: [[ferramentas/ffmpeg]] · [[ferramentas/whisper]] · [[HOME]].
