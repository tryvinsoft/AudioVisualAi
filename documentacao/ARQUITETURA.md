# Arquitetura e contratos v0.1

Os agentes são operadores substituíveis da mesma infraestrutura. A CLI é o contrato de execução; arquivos Markdown/JSON são o contrato de continuidade. Nenhum fornecedor de LLM é dependência do núcleo. Plataformas externas são adaptadores opcionais.

```mermaid
flowchart LR
  C[Codex] --> S[Skills compartilhadas]
  A[Claude Code] --> S
  U[Usuário] --> CLI[CLI Python]
  S --> CLI
  CLI --> P[Projetos Markdown e JSON]
  CLI --> V[JSON Schema e validações]
  CLI --> R[FFmpeg e motion em CPU]
  CLI --> X[Adaptadores externos]
  S --> K[Vault Markdown e busca textual]
  P --> K
```

`storage.py` oferece escrita atômica e journal para alterações de vários arquivos; `project.py` gera estado/handoff, checkpoint e aprovação; `validation.py` combina JSON Schema 2020-12 com intervalos/IDs/checksums. `render.py` monta cenas e mixa áudio; `motion/` gera frames programáticos. `reference.py` produz evidências locais e proposta de planejamento. `knowledge.py` consulta o Vault e `rag.py` faz a busca híbrida. `agency.py` valida os contratos da [agência multiagentes](AGENCIA_ARQUITETURA.md), ainda sem agentes ativos.

## Persistência

Cada produção tem PROJECT, STATUS, TASKS, DECISIONS, HANDOFF, CHANGELOG, manifest, timeline, assets e approvals. Manifest é a fonte estruturada de checkpoint; STATUS/HANDOFF são projeções geradas. Documentos criativos e tarefas continuam editáveis e preservados por checkpoints. Mutações concorrentes são recusadas por `.studio.lock`. O journal `.studio-pending.json` permite `recover`; um lock abandonado exige verificar PID antes de removê-lo. O mecanismo é local, sem locks distribuídos ou sincronização de vários computadores.

Assets copiados pelo CLI têm até 100 MiB, origem, licença e SHA-256. Projetos novos nunca sobrescrevem diretórios existentes. Arquivos de mídia e renders permanecem locais, ignorados pelo Git. Backup e transporte desses arquivos devem acompanhar seus catálogos; somente Git não carrega mídia ignorada para outra máquina.

## Timeline universal

Schema versionado `1.0`, FPS inteiro de 1–120, resolução e duração em frames. Cenas usam intervalos globais contíguos `[start,end)`. Eventos usam os mesmos frames e IDs únicos; `scene_id` restringe o intervalo e `asset_id` referencia o catálogo. FPS racional como 30000/1001 ainda requer normalização/retiming explícito, não é representado sem perda nesta versão.

| Fonte/evento | Backend inicial |
|---|---|
| color | Fundo e título com oscilação horizontal; fixture de engenharia |
| video | Asset local, corte por `source_in_frame`, escala/padding, fonte preservada |
| image | Asset local mantido por duração; não representa animação de personagem |
| motion | `scene.motion` editável; quatro composições programáticas via Pillow/FFmpeg |
| external | Representável, produção pendente em outro backend; render recusa |
| narration/dialogue/music/sfx/foley/ambience | Asset de áudio, ganho dB, offset e duração, delay em amostras e mixagem |
| tone | Sinal sintético para teste de sincronização; frequência/ganho |
| subtitle | Texto incorporado por frame, SRT/VTT ordenados e recortados por cena |
| cut | Cortes implícitos entre cenas; marcador explícito vazio de 1 frame na fronteira |
| character/movement/expression/camera/light/counter/vfx/transition/animation/lip-sync/motion-graphic | Representação disponível; eventos explícitos requerem novos adaptadores e são recusados no trecho renderizado |

As composições motion têm seus contadores, câmera projetada e máscaras no código determinístico, controlados pelo progresso da cena. Isso não implementa ainda os eventos independentes de câmera/contador da timeline. Não descartar silenciosamente eventos não suportados. Render parcial não depende de eventos fora do intervalo selecionado, mas exige integridade geral do catálogo.

Parâmetros implementados: áudio aceita `gain_db`, `source_in_frame` em frames do projeto; tom aceita `frequency`, `gain_db`; legenda aceita `text`. Motion aceita template, title, palette, motion_blur, product, claims e duration. Textos/claims precisam caber nas restrições do renderer e ter evidências; nenhuma fonte prova sozinha veracidade comercial. O schema geral não substitui o preflight do backend.

## Render e limites

Preview reduz a maior dimensão a 640 pixels; FPS e tempo são preservados. Montagem FFmpeg inicial é limitada a 120s por execução e até 4K, com H.264/AAC, libx264, yuv420p e dimensões pares. Isso é limite de entrada, não certificação de desempenho em 4K. Motion em CPU tem limite adicional de 30s/cena, 60fps, dimensões pares >=32 e até 1920×1080 pixels de área. Produções maiores devem ser divididas. Supersampling temporal 1–4 aumenta custo.

Saídas únicas em previews/exportacoes incluem MP4, `.qc.json`, SRT e VTT. QC verifica streams, duração por frames, FPS, tamanho, codec e decodificação; registra análise de volume. Não avalia legibilidade criativa, naturalidade, anatomia ou inteligibilidade. Sem ducking automático, color grading avançado, detecção semântica de silêncio ou alinhamento de fonemas implementados.

`--final` exige aprovação atual do hash de storyboard/timeline/assets. O registro é uma declaração auditável inserida após autorização humana; JSON não autentica identidade nem impede um operador malicioso de editar aprovações. Não há assinatura digital. Previews não aprovam uma produção. Novas chamadas pagas devem conferir aprovação/orçamento no caller; a API de síntese bloqueia por padrão.

## Motion e referências

Seleção por regras locais transparentes retorna candidatos/motivo/confiança; um empate ou briefing genérico exige revisão criativa. Override explícito vence a recomendação. `motion-init` grava o motivo em motion-selection.json e um storyboard rascunho; não baixa logotipos, produtos ou vídeos.

Os quatro previews usam fontes editáveis e recursos sintéticos identificados. Mapa não é geografia histórica; UI não representa funcionalidades de produto real; mesh projetado não é um render PBR. Script Blender de produto foi executado no host e gera frames válidos em CPU, sem denoiser. Referências originais mantêm crédito e licença/autorização não inferida.

`reference-analyze` inspeciona no máximo 120s, extrai até 12 frames, contact sheet, cortes candidatos por limiar, metadata e proposta external de storyboard/timeline. Não faz download, transcrição ou interpretação automática de câmera/voz/cores. Um falso corte por movimento deve ser corrigido pelo agente. URLs de marca são analisadas com ferramentas disponíveis da sessão e registradas em BRAND.md, sem crawler ou login implícito.

## Estilos, efeitos e edição por fala

```text
gravação + transcrição → cutting → semantic → editing → timeline comum → render
                            folha de estilo + identidade ↑   efeitos ↑ (frames)
```

- `styles.py`: folhas, identidades, ajustes e medição de referências. `cutting.py`: plano de cortes. `semantic.py`: inserções pela fala. `editing.py`: produção e storyboard. `sfx.py`: sons sintetizados. `effects/`: registro e composição.
- Eventos `motion-graphic`, `vfx`, `transition`, `counter` e `camera` renderizam quando `params.effect` aponta um efeito registrado; sem isso, continuam recusados. `matte_asset` e `plate_asset` trazem máscara e fundo.
- `angles.py`: ângulos por recorte e preparo de refilmagem, sem chamada externa. Planos com giro viram eventos `camera` com `angulo-virtual`.
- `scene.framing` recorta a imagem (`scale`, `x`, `y`). Narração aceita `fade_ms` nas emendas.
- Limites: composição até 1080p; gravação até 30 min; edição até 120 s; arquivo importado até 100 MiB.

### Ligação com o restante do pipeline

| Ferramenta | Como participa | Situação nesta expansão |
|---|---|---|
| FFmpeg, Whisper | Medição, cortes, transcrição, montagem | Executados |
| Fish Audio, ElevenLabs | Narração gerada entra como gravação ou áudio da timeline | Contrato existente; nada foi gerado |
| HyperFrames, Three.js, Blender | Clipes entram como vídeo, B-roll ou fundo dos efeitos | Importação comum; combinação não testada |
| ComfyUI, FLUX, LTX | Imagens e clipes entram como B-roll com origem e licença | Sem pesos instalados |
| Real SFX, Earshot, Openverse | Alternativas aos sons próprios, como assets licenciados | Não usados aqui |
| Lemo-Opuscar, Open Higgsfield Skills | Referência de direção | Só pesquisa |

## Extensão

Um backend novo deve declarar capacidades/requisitos, converter a timeline, recusar recursos não suportados, preservar fontes e gerar evidência de execução. Versione dependências e registre custos/licenças/testes em ferramentas/manifest.json. Uma skill nova deve orientar tarefa concreta, viver em shared-skills e ser instalada por links. Conhecimento deve obedecer aos metadados e evidências do Vault; índices futuros serão derivados, não substitutos das fontes.
