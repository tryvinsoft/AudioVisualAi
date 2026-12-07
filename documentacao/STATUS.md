# Estado do estúdio — 2026-12-07

Fundação funcional, 42 skills compartilhadas e quatro demonstrativos aprovados e exportados localmente. O estúdio ainda não entrega acabamento profissional; o [roadmap](../ROADMAP.md) separa o que foi testado do que falta.

## Executável e testado

- CLI Python, projetos com dez arquivos de continuidade, checkpoint, lock/journal, schemas e aprovação por hash.
- FFmpeg/FFprobe: render, cortes, mixagem, legendas, cenas parciais e QC técnico.
- Quatro workflows de motion em CPU e extração de evidências de referência local.
- 42 skills (33 próprias e nove `ig-*` de terceiros), 84 links, reconhecidas por Codex e Claude Code sem enviar prompt aos modelos. [Evidência](client-skills-test.json).
- Vault com 33 notas, busca textual e grafos. Graph, Local Graph, Canvas e Bases abriram no Obsidian 1.15.1 em cópia isolada. [Evidência](obsidian-native-test.json).
- Whisper.cpp tiny: transcreveu duas palavras humanas em português, mas falhou numa amostra sintética de 11,6s. Não usar sem revisão.
- yt-dlp com fixture local; Real SFX com sons sintéticos; consulta de metadados no Openverse.
- Three.js e HyperFrames geraram clipes curtos. ComfyUI executou um job sem modelo, em CPU. [Teste conjunto](multi-engine-test.json).
- Lip sync experimental em personagem 2D, guiado por fonemas da própria voz sintética. [Escopo](LIP_SYNC_FIXTURE.md).

## Produções

`proposta-e-se-gravidade`, `proposta-pov-estufa`, `proposta-comercial-lume` e `proposta-edicao-bancada` foram aprovadas pelo usuário para exportação local e passaram no QC técnico. São vídeos de cerca de 9s em 640×360, com voz-guia sintética e visuais procedurais. [Detalhes](DEMONSTRATIVOS.md) e [arquivos](exportacoes-locais.json). Os cinco `demo-*` são fixtures técnicos sem aprovação.

## Problemas e limites

- **Blender 3.0.1 executa, mas o render registrado está preto:** `blender-produto.png` tem valor máximo 1 de 255. O `passed` do teste conjunto verifica montagem e frames, não conteúdo visual. Corrigir antes de usar.
- Disco com cerca de 2 GiB livres; RAM de 7,5 GiB.
- Driver NVIDIA 595.112.07 responde: RTX 3050 com 4 GiB de VRAM. Nenhum render ou modelo foi testado na GPU.
- Fish Audio e ElevenLabs sem áudio real; FLUX e LTX sem pesos instalados.
- Instagram somente em rascunho/manual; Publora, Apify e Pixfaro não configurados.
- Nenhuma avaliação por audição. QC técnico não certifica qualidade artística.

## Próximo marco

Corrigir o render do Blender, liberar disco e escolher uma produção para acabamento em resolução de entrega, com referências analisadas, voz autorizada e revisão humana.
