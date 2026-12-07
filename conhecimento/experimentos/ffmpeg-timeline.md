---
id: experimento-ffmpeg-timeline-v1
titulo: Timeline e montagem verificável com FFmpeg
tipo: experimento
categoria: experimentos
descricao: Evidências locais de renderização, continuidade e sincronização do núcleo.
status: testado
ferramentas: [FFmpeg, FFprobe, Python]
tags: [timeline, renderizacao, audio, continuidade]
fontes: ["https://ffmpeg.org/ffmpeg.html", "https://ffmpeg.org/ffprobe.html"]
criado_em: "2026-12-07"
ultima_revisao: "2026-12-07"
versao: "1.0.0"
dependencias: []
projetos: [demo-infraestrutura]
testes: ["testes/test_render.py", "testes/test_project.py", "documentacao/VALIDACAO.md"]
limitacoes: ["Fixtures sintéticos; não avaliam qualidade criativa ou fala real.", "Sem teste de desempenho 4K longo."]
agente_responsavel: codex
---

# Timeline e montagem com FFmpeg

Objetivo: produzir mídia real a partir de frames inteiros, preservar fontes e permitir retomada entre agentes.

## Implementação e parâmetros

FFmpeg/FFprobe 4.4.2, H.264/AAC, yuv420p, 24fps, 640×360, duas cenas de 48frames. Títulos em movimento, legendas e tom de 660Hz começando no frame48. Fontes e comandos em [testes de render](../../../testes/test_render.py) e [CLI](../../../core/studio/cli.py).

## Testes e resultados

Render real, decodificação, contagem de96frames, FPS/resolução/codecs, legendas SRT/VTT, frames visuais diferentes durante o movimento, silêncio antes do evento e sinal depois de2s. Um teste corta vídeo sintético existente, mixa um asset de áudio e confirma hashes dos originais. Outro renderiza cena isolada e reposiciona legendas.

Estado persistente foi ensaiado por três checkpoints com rótulos Codex→Claude→Codex; documentos criativos são preservados. Isso valida o formato de estado, não sessões reais dos clientes. Falha de escrita simulada recupera uma transação a partir do journal. Aprovação/revogação/invalidação são testadas apenas em diretórios temporários.

## Erros e soluções

Uma revisão independente detectou caminho raiz calculado incorretamente, campos vazios capazes de invalidar estado, marcador de corte sem contrato, rejeição de eventos externos ao render parcial e sidecars de legenda sem ordenação. As correções têm testes de regressão. Não repetir caminhos calculados sem teste contra a raiz real.

## Reutilização e limites

Use `demo`, `render --scene`, `probe`, `qc`, `checkpoint` e `recover`. Conferir [evidências consolidadas](../../../documentacao/VALIDACAO.md). QC técnico não escuta áudio nem aprova arte. Preview não substitui storyboard aprovado. Consultar [[HOME]] e as notas de ferramentas/FFmpeg no índice do Vault.
