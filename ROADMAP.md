# Roadmap verificável

Atualização: 2026-12-07. Estados: planejado → implementado → testado → validado para um escopo registrado. Instalação ou criação de arquivos não encerra uma fase.

| Fase | Estado atual | Evidência/critério restante |
|---|---|---|
| 1 Fundação | Implementada e testada | 42 skills reconhecidas pelos dois clientes; continuidade criativa em sessões reais consecutivas ainda pendente |
| 2 Essenciais | FFmpeg validado em fixtures; Whisper.cpp e yt-dlp com testes mínimos | Transcrição de fala real mais longa e TTS real pendentes |
| 3 Direção | Skills e planejamento implementados | Quatro estudos e templates; produção criativa com pesquisa 3–5 fontes/Story Bible/storyboard aprovado ainda pendente; Lemo/Higgsfield pesquisados |
| 4 Visual | Motion CPU testado; Three.js, HyperFrames e ComfyUI com testes mínimos | Blender corrigido com um frame de produto; Three.js validado na GPU; FLUX/LTX, biblioteca de rigs e câmera avançada pendentes |
| 5 Engenharia | Timeline, montagem, mixagem inicial, legendas e QC técnico testados; lip sync 2D experimental | Ducking, correção de cor, alinhamento com fala gravada, qualidade perceptual e export longo pendentes |
| 6 Demonstrações | Quatro demonstrativos aprovados e exportados em 640×360 | Referências, resolução de entrega, voz natural, audição e material bruto real pendentes |
| 7 Aprimoramento | Vault e busca textual iniciais; evolução contínua | Reuso medido, otimização, novas skills/adaptadores e revisão periódica de recuperação |

## Entregas adicionais solicitadas

- [x] Preservar prompts e créditos, criar quatro workflows e seleção explicável substituível.
- [x] Componentes programáticos, previews CPU e testes de técnicas/frames.
- [x] Preparar análise local de referência com frames, contact sheet e storyboard/timeline propostos.
- [x] Implantar Vault compartilhado, propriedades, templates, Canvas, busca textual e verificação de metadados/links.
- [x] Registrar estratégia futura de RAG sem embeddings, banco vetorial ou plugins instalados.
- [x] Validar descoberta das skills nos dois clientes.
- [x] Adicionar sergebulaev/instagram-skills em modo rascunho/manual.
- [ ] Validar continuidade criativa em sessões reais consecutivas dos dois clientes.
- [x] Obter aprovação do usuário e exportar localmente os quatro demonstrativos.
- [ ] Levar uma produção ao acabamento final, com referências, voz e revisão perceptual.
- [x] Corrigir o render preto do Blender.
- [ ] Confrontar PBR/luz/DOF com referências e registrar limitações.
- [x] Instalar Whisper.cpp isolado e transcrever uma fala curta conhecida.
- [ ] Avaliar transcrição e alinhamento com fala humana mais longa; o modelo tiny falhou na amostra sintética.
- [ ] Estimar custo e validar Fish/ElevenLabs com voz autorizada; confirmar disponibilidade de Mario na conta.
- [ ] Selecionar um workflow mínimo de Lemo/Higgsfield/ComfyUI e revisar requisitos/commit/licença antes de instalar.

## Atividade permanente de conhecimento e RAG

- [ ] **A cada fase concluída ou crescimento significativo**, executar `knowledge-check` e `knowledge-maturity`, atualizar `documentacao/knowledge-maturity.json` e `documentacao/RAG_STRATEGY.md`, e registrar decisão/motivo. Esta atividade volta a ficar pendente após cada revisão.
- [ ] Medir consultas, dificuldade, repetições, contexto e qualidade por amostra de tarefas reais; métricas inexistentes permanecem desconhecidas. Uso de `--record` é opt-in, com log local ignorado pelo Git.
- [x] Implementar o piloto de RAG textual com índice incremental, BM25, suporte a embeddings locais e avaliação.
- [ ] Comparar modelos de embeddings no piloto, após autorização de download, e adotar somente se passar no critério da estratégia.
- [ ] Acrescentar consultas reais do usuário à avaliação.
- [ ] Graph RAG e multimodal ficam posteriores à avaliação do RAG textual; Markdown/Git e Obsidian permanecem independentes do mecanismo.

Não há automação agendada externa. A periodicidade é uma regra de manutenção do repositório e deve ser executada pelos agentes ao terminar marcos.
