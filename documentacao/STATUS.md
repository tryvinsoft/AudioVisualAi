# Estado do estúdio — 2026-12-07

Fundação funcional, 48 skills compartilhadas e quatro demonstrativos aprovados e exportados localmente. O estúdio ainda não entrega acabamento profissional; o [roadmap](../ROADMAP.md) separa o que foi testado do que falta.

## Executável e testado

- CLI Python, projetos com dez arquivos de continuidade, checkpoint, lock/journal, schemas e aprovação por hash.
- FFmpeg/FFprobe: render, cortes, mixagem, legendas, cenas parciais e QC técnico.
- Quatro workflows de motion em CPU e extração de evidências de referência local.
- 48 skills (39 próprias e nove `ig-*` de terceiros), 96 links, reconhecidas por Codex e Claude Code sem enviar prompt aos modelos. [Evidência](client-skills-test.json).
- Vault com 46 notas, busca textual e grafos. Graph, Local Graph, Canvas e Bases abriram no Obsidian 1.15.1 em cópia isolada. [Evidência](obsidian-native-test.json).
- 53 efeitos programáticos e 18 folhas de estilo; cortes, motion, legenda e som a partir da fala, testados numa [gravação sintética](../conhecimento/experimentos/edicao-por-fala.md). Gravação humana, máscaras reais e demonstrativos aprovados estão pendentes.
- Vários ângulos a partir de uma câmera parada, testados com [personagem desenhado](../conhecimento/tecnicas-de-edicao/UMA-CAMERA-VARIOS-ANGULOS.md). Refilmagem por IA só preparada, sem chamada a modelo. O caminho na GPU própria (`refilm-plan --engine local`) ainda não foi testado em hardware real. [Caminhos, custos e roteiro](VARIOS_ANGULOS.md).
- Whisper.cpp tiny: transcreveu duas palavras humanas em português, mas falhou numa amostra sintética de 11,6s. Não usar sem revisão.
- yt-dlp com fixture local; Real SFX com sons sintéticos; consulta de metadados no Openverse.
- Three.js e HyperFrames geraram clipes curtos. ComfyUI executou um job sem modelo, em CPU. [Teste conjunto](multi-engine-test.json).
- Lip sync experimental em personagem 2D, guiado por fonemas da própria voz sintética. [Escopo](LIP_SYNC_FIXTURE.md).
- Piloto de RAG textual: `rag-search` híbrido com `embeddinggemma:300m` local. [Medições e limites](RAG_STRATEGY.md).

## Produções

`proposta-e-se-gravidade`, `proposta-pov-estufa`, `proposta-comercial-lume` e `proposta-edicao-bancada` foram aprovadas pelo usuário para exportação local e passaram no QC técnico. São vídeos de cerca de 9s em 640×360, com voz-guia sintética e visuais procedurais. [Detalhes](DEMONSTRATIVOS.md) e [arquivos](exportacoes-locais.json). `e-se-um-real-por-segundo` é um Reel 3D de 28s com personagem articulado, voz Piper e trilha original, aprovado pelo usuário e exportado em 1080×1920. `tryvin-da-gaveta-ao-ar` é um Reel de marca de 31,7s, com a voz Eduardo da Fish, em animatic (r2) e aguardando aprovação. Os cinco `demo-*` são fixtures técnicos sem aprovação.

## Problemas e limites

- **Blender 3.0.1 corrigido:** o render saía preto porque o denoiser vinha ligado num pacote compilado sem OpenImageDenoise. O script agora o desliga quando falta suporte e rejeita imagens pretas. Sem denoiser, o ruído exige mais amostras; só a visualização Standard está disponível.
- Disco com cerca de 149 GiB livres; RAM de 7,5 GiB.
- RTX 3050 com 4 GiB de VRAM: Three.js renderizou 840 frames 1080×1920 via Chrome/Vulkan. Modelos de IA ainda não testados na GPU.
- Fish Audio e ElevenLabs com comandos de saldo, vozes, estimativa e geração com teto; consultas reais funcionaram nos dois. A Fish gerou falas de teste e cobrou também no modelo anunciado como grátis. O Reel r3, com a voz Eduardo, foi aprovado e exportado; o áudio é de teste, só para uso não comercial; FLUX e LTX sem pesos instalados.
- Chatterbox pt-BR e VoiceStudio são opções de voz local em `voice-generate`, para o outro computador do usuário. Testados só com voz simulada; nada instalado. [Instalação e licenças](INTEGRACOES.md).
- Instagram somente em rascunho/manual; Publora, Apify e Pixfaro não configurados.
- Nenhuma avaliação por audição. QC técnico não certifica qualidade artística.

## Agência multiagentes

Fase 1 concluída em código e documentação, aguardando revisão do usuário: [auditoria](AGENCIA_AUDITORIA.md), [arquitetura](AGENCIA_ARQUITETURA.md) e [roadmap](AGENCIA_ROADMAP.md). Só contratos e regras são executáveis; nenhum dos sete agentes está ativo.

## Próximo marco

Definir se `e-se-um-real-por-segundo` terá uso comercial, o que exige confirmar a licença e gerar a voz no modelo pago, e preparar a publicação manual.
