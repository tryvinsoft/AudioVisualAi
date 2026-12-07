# Validação — 7 de dezembro de 2026

**135 testes passaram** no ambiente isolado Python3.10.12, executando `.venv/bin/python -m unittest discover -s testes -v`. Resultado bruto em [test-results.txt](test-results.txt); resumo estruturado em [validation.json](validation.json). Não são testes de qualidade publicitária nem sessões reais de troca de clientes.

## Atualização após a expansão

Esta seção prevalece sobre os registros da primeira fase, mantidos abaixo como histórico.

- 47 skills e 94 links; descoberta confirmada nos dois clientes.
- 48 efeitos executados em cena sintética, com mudança de imagem, ficha e preview conferidos; rastreamento comparado a um movimento conhecido.
- Cortes, edição semântica, B-roll, sons e legendas montados e renderizados a partir de gravações sintéticas. [Experimento](../conhecimento/experimentos/edicao-por-fala.md). Sem gravação humana, máscara real ou audição.
- Quatro demonstrativos aprovados pelo usuário, exportados e com QC técnico aprovado.
- Whisper.cpp, yt-dlp, Real SFX, Three.js, HyperFrames e ComfyUI com testes mínimos; Obsidian aberto em cópia isolada.
- Render preto do Blender corrigido e coberto por teste. Falha conhecida: transcrição tiny incorreta na amostra sintética.
- Driver NVIDIA responde, 4 GiB de VRAM; Three.js testado na GPU.

## O que foi executado na primeira fase

| Escopo | Evidência e resultado |
|---|---|
| Instalação | `uv lock` e `uv sync --frozen` instalaram dependências pequenas com versões/checksums em uv.lock; `.venv` local de24MiB, ignorada pelo Git |
| Preservação | Hash do prefixo original de MASTER_PROMPT confirmado; extensões anexadas; MOTION_GRAPHICS_PROMPTS manteve hash; quatro originais separados com crédito @o.bonatti |
| Estado entre agentes | Criação completa, checkpoints com rótulos Codex→Claude→Codex, documentos criativos preservados, sem aprovação inferida |
| Robustez | IDs/intervalos/referências inválidos recusados, paths/symlinks externos recusados, lock concorrente, transação interrompida e recuperada |
| Aprovação | Ausência, alteração de artefatos e revogação impedem final; autorização simulada somente em fixtures temporárias testa o caminho positivo |
| FFmpeg/FFprobe | MP4 real96frames24fps640×360 H.264/AAC, decodificação completa, movimento entre frames, corte de vídeo, áudio importado e hashes dos originais preservados |
| Sincronização | Tom começa no frame48; teste mede silêncio anterior e sinal após2s; legendas incorporadas, SRT/VTT ordenados e rebase em render parcial |
| Motion | Quatro MP4s reais320×180/24fps/48frames, keyframes distintos e determinísticos; easing, máscara, paralaxe, UI, blur temporal e profundidade de mesh; integração com timeline/áudio/legendas |
| Referência | Vídeo sintético local → metadata, frames, contact sheet, cortes candidatos, storyboard e timeline propostos; sem download ou interpretação fictícia |
| Skills | 18 frontmatters conferidos pelo validador local; instalador idempotente/preservação/conflitos/read-only testados;36links relativos reais completos |
| Vault | 32notas,149links internos,1Canvas; YAML/IDs/status/datas/dependências/links e Canvas sem erros;11templates e catálogo Bases conferidos como arquivos |
| Recuperação textual | Filtros e ranking com acentos, trechos limitados e linhas de origem, relações/backlinks, exclusão de templates/symlinks, logging opt-in sem texto da consulta |
| Maturidade | Contagem de documentos sozinha não propõe RAG; sinais qualitativos podem motivar comparação mesmo abaixo de100; relatórios não inventam tokens/dificuldade; export parcial não conta como projeto concluído |
| Adaptadores | Fish/ElevenLabs/Openverse/Whisper/yt-dlp com contratos mock, timeout, guards de custos/download/modelo e preservação de saídas; mocks não certificam serviço real |
| Openverse ao vivo | Consulta pública de áudio com page_size1 passou e retornou metadata/licença; [evidência](openverse-live-test.json). Nenhuma mídia baixada |

## Artefatos reproduzíveis

Cinco produções técnicas persistidas em projetos/: demo-infraestrutura, demo-editorial-documentary, demo-ecommerce-commercial, demo-software-advertisement e demo-product-3d. [smoke-results.json](smoke-results.json) aponta os MP4s/QC locais. Previews e mídia são ignorados pelo Git; o código, timeline e documentos permanecem versionáveis. Aprovações desses demos continuam vazias.

[Contact sheet dos quatro estudos](motion-contact-sheet.jpg) foi inspecionado visualmente: as composições mostram progressão de mapa/camadas, continuidade de pacote, mudanças de UI e perspectiva do produto. São recursos sintéticos e animatics técnicos, sem alegação de campanhas finalizadas, fidelidade de marca, fatos históricos ou materiais físicos. Não houve escuta de áudio; os testes mediram sinais e volume.

Comandos principais para reproduzir:

```bash
source .venv/bin/activate
python3 -m unittest discover -s testes -v
python3 scripts/sync_skills.py --check
python3 -m studio validate projetos/demo-infraestrutura
python3 -m studio render projetos/demo-infraestrutura
python3 -m studio motion-prepare projetos/demo-product-3d
python3 -m studio knowledge-check
python3 -m studio knowledge-search "iluminação produto 3D" --limit 3
python3 -m studio knowledge-maturity --output documentacao/knowledge-maturity.json
```

## Compatibilidade e limites materiais

Codex0.114.0 respondeu --version fora da sandbox; Claude Code2.1.333 respondeu localmente. Os36links estão instalados e apontam à fonte única. Não iniciamos inferência paga para conferir descoberta/interpretação das skills em sessões reais de ambos os clientes. Essa validação permanece pendente.

Obsidian AppImage foi localizado e configs de Vault, Canvas e Bases foram validados como arquivos. Abertura/aparência no aplicativo ainda pendentes. Nenhum plugin comunitário foi instalado. RAG, embeddings, banco vetorial, reranking, Graph RAG e multimodal não foram implementados.

TTS real/clonagem de voz, Whisper com checkpoint e downloads de referência por yt-dlp continuam sem teste de artefato real. Não confirmar Mario - Excited sem acesso à biblioteca da conta. Blender/Three.js/ComfyUI/FLUX/LTX/Lemo/Higgsfield/HyperFrames foram pesquisados, sem prometer instalação completa. A fonte Blender compila e mostra help, mas não foi executada com bpy.

O host tem pouca RAM/disco e driver NVIDIA indisponível. Os testes leves não demonstram performance4K, cenas generativas, animação natural de personagens, PBR, DOF física, lip sync ou acabamento profissional. Esses itens permanecem explicitamente no roadmap. Nenhum download grande, serviço pago ou mudança de driver/sistema foi realizado.
