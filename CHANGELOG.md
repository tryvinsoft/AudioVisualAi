# Histórico do estúdio

## Agência multiagentes — 2026-12-07

- Fase 1: auditoria, arquitetura, roadmap e decisões 21 a 31; contratos, permissões e política de revisão em `agency.json` e `agency.schema.json`, com `agency-show`, `agency-check` e testes. Nenhum agente ativo.

## 0.1.0 — 2026-12-07

- Preservadas especificação original e extensões de motion graphics, Obsidian e planejamento de RAG, com proveniência por hashes.
- Criadas regras centrais e instruções específicas para Codex/Claude Code, instalação por links e manifesto de skills.
- Implementados CLI, projetos persistentes, checkpoints, recuperação de transações, schemas e gate de aprovação por artefato.
- Implementados cortes de mídia, render parcial, títulos, composição/mixagem inicial, SRT/VTT e QC técnico com FFmpeg/FFprobe.
- Adicionados adaptadores de Fish/ElevenLabs/Openverse, Whisper e yt-dlp com testes simulados/guardas; validação remota e transcrição real pendentes.
- Criados quatro estudos de motion com créditos, templates, seleção explicável, componentes CPU, mesh projetado e extração de referências locais.
- Configurado Vault Markdown/Obsidian com templates, Canvas, pesquisa textual, metadados e avaliação de maturidade. RAG mantido no planejamento.
- Documentados ambiente, conflitos de versões, custos/licenças e limites, sem downloads grandes, APIs pagas ou alterações em código de terceiros.
- Adicionadas nove skills `ig-*` de sergebulaev/instagram-skills 1.0.36 (MIT), com lock de hashes e suporte a pacotes de terceiros no instalador. Total: 42 skills, 84 links. Publicação automática não configurada.
- Exportados localmente quatro demonstrativos aprovados; registrados testes mínimos de Whisper.cpp, yt-dlp, Real SFX, Three.js, HyperFrames e ComfyUI.
- Corrigidos STATUS, HANDOFF, ROADMAP e manifesto; registrado o render preto do Blender como problema aberto.
- Corrigido o render preto do Blender, com teste real e rejeição de frames uniformes.
- Criado, aprovado e exportado em 1080×1920 o Reel `e-se-um-real-por-segundo`; adicionados voz local Piper e `burn_in` nas legendas.
- Adicionados `voice-status`, `voice-list`, `voice-estimate` e `voice-generate` para Fish Audio e ElevenLabs. Fish testada com síntese real; ElevenLabs só com consultas.
- Adicionada a regra de fala natural nos roteiros, com propostas de novas falas para os demonstrativos. Reel remontado na revisão r3 com a voz Eduardo, aprovado e exportado.
- Adicionadas 18 folhas de estilo, quatro identidades neutras, 48 efeitos programáticos, cortes por fala, edição semântica e aprendizado de estilo, com cinco skills (47 no total, 94 links) e cinco workflows. Estudo de Fernando DS registrado com créditos.
- A timeline aceita efeitos da biblioteca e enquadramento por cena; a transcrição local passa a ter tempos estimados por palavra.
- Adicionados vários ângulos a partir de uma câmera parada: `angle-plan`, `refilm-plan`, `edit-init --angles`, cinco efeitos (53) e a skill `multi-angle-editing` (48, 96 links), a partir de artigo de Gabriel Adamuchi, com crédito. Corrigidos falso congelamento em plano aberto e fio preto na borda de recortes.
- Adicionado `refilm-plan --engine local` e `scripts/refilm_local.py`, que preparam e rodam novos ângulos na GPU do usuário pelo WanGP. Testado só com gerador simulado; nenhum modelo baixado.
- Documentados os três caminhos para novos ângulos, com custos, licenças e roteiro para a GPU de 12 GB, em `documentacao/VARIOS_ANGULOS.md`.
- Adicionado o piloto de RAG textual: `rag-index`, `rag-search`, `rag-status` e `rag-eval`. Busca híbrida com `embeddinggemma:300m` local, escolhida por comparação entre três modelos.
- Adicionados `chatterbox` e `voicestudio` como provedores de voz locais opcionais, com servidor para o Chatterbox pt-BR. Sem modelo instalado; testes com voz simulada.
- Criado o Reel de teste `tryvin-da-gaveta-ao-ar`, com a marca tryvinsoft, aguardando aprovação; `legenda-palavra` ganhou o parâmetro `contorno` para fundos claros.
- Salva a marca tryvinsoft na biblioteca: identidades `tryvinsoft` e `tryvinsoft-claro`, logos, símbolo em SVG, fonte Outfit e regras de uso.
