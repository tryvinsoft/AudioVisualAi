# Auditoria para a agência multiagentes — 2026-12-07

Retrato da `main` em `682ecde`, antes da evolução pedida pelo usuário. A proposta está em [AGENCIA_ARQUITETURA](AGENCIA_ARQUITETURA.md) e o plano em [AGENCIA_ROADMAP](AGENCIA_ROADMAP.md).

## Conclusão

O estúdio já produz vídeo com continuidade, aprovação e controle de custo. O que não existe é a operação em volta: fila de tarefas, contexto por marca, pesquisa registrada em dados, revisão com nota, publicação, anúncios e métricas. O Editor é o papel mais adiantado, e o Espião, o Social Media e o Revisor têm skills prontas para aproveitar. O Gestor de Tráfego e o Analista partem quase do zero.

Como foi feita: leitura do núcleo, schemas, adaptadores, workflows, skills e documentação; execução dos 167 testes, todos aprovados em 86 s; `knowledge-check` sem erros; conferência dos links das skills; consulta às páginas oficiais das plataformas. Nada foi publicado nem gasto. Testes e `knowledge-check` rodaram na pasta de trabalho, que também continha arquivos ainda não mesclados do vídeo do Bolota.

## Arquitetura atual

Codex e Claude Code operam a mesma CLI Python. Não há agente autônomo no núcleo: quem interpreta e cria é a sessão aberta pelo usuário, orientada pelas skills.

| Parte | O que faz | Reaproveitamento |
|---|---|---|
| `storage.py`, `project.py`, `validation.py` | Escrita atômica, journal, lock por produção, checkpoint, aprovação por hash | Base da produção; o padrão de aprovação serve para publicar e anunciar |
| `render.py`, `editing.py`, `cutting.py`, `semantic.py`, `effects/`, `motion/`, `angles.py` | Montagem, cortes pela fala, inserções, 53 efeitos, ângulos | Ferramentas do Editor, sem mudança |
| `media.py` | Duração, FPS, codec, decodificação e volume | Parte técnica do Revisor |
| `reference.py`, `styles.py` | Frames, cortes candidatos, medições de estilo | Ferramentas do Espião |
| `adapters/` | Fish, ElevenLabs, vozes locais, Whisper, yt-dlp, Openverse | Modelo para adaptadores novos: sem redirecionamento, sem vazar segredo, sem repetição paga |
| `knowledge.py`, `rag.py`, `graphs.py` | Vault, busca híbrida local e grafo HTML offline | Memória compartilhada; o grafo é a base do painel |
| `shared-skills/` | 48 skills, sendo nove `ig-*` de terceiros | Procedimentos de cada agente |
| `biblioteca/` | 18 folhas, identidades e marca tryvinsoft | Contexto visual por marca |

## Agentes pedidos e o que existe

| Agente | Já existe | Falta |
|---|---|---|
| AI Director | `video-director` dirige uma produção; `plan` lista etapas | Fila, dependências entre produções, prioridades, custo total, eventos |
| Espião | `viral-research`, `reference-video-analysis`, `ig-hook-extractor`, `reference-info`, `reference-analyze` | Coleta estruturada, dossiês, histórico e roteiros ligados à evidência |
| Social Media | `storytelling`, seis skills `ig-*` de escrita e planejamento, `brand-style-guide` | Calendário, briefing em contrato, estado das publicações |
| Video Editor | Pipeline completo até exportação | Receber briefing e relatório de revisão como entrada; variações e thumbnails |
| Revisor | `quality-control`, `motion-design-review`, `ig-humanizer`, comando `qc` | Independência do Editor, nota, veredito, ciclo com limite |
| Gestor de Tráfego | Nada | Tudo |
| Analista | `knowledge-curator` registra experimentos | Coleta de métricas, comparação, aprendizado dirigido |

## Integrações

Estado do estúdio conferido no host; regras das plataformas conferidas nas fontes ligadas, em 2026-12-07.

| Integração | Situação | Consequência |
|---|---|---|
| FFmpeg, Pillow, Whisper.cpp tiny | Funcionam; transcrição exige revisão | Base do Editor |
| Fish Audio, ElevenLabs | Chaves preenchidas; a Fish já gerou fala | Uso com teto e autorização |
| Buffer | Conector da conta Claude com um canal comercial do Instagram da tryvinsoft. O plano informa três canais e dez posts agendados. Só foi consultado | Caminho mais curto para publicar e ler métricas. Não é acessível ao Codex nem à CLI |
| Publora, Apify, Pixfaro | Sem chave | Desativados |
| [YouTube Data API](https://developers.google.com/youtube/v3/determine_quota_cost) | Sem chave. Cota padrão de 100 buscas por dia e 10.000 unidades para as demais leituras | Melhor primeira fonte automática, sem tarifa |
| [Biblioteca de Anúncios da Meta, API](https://developers.facebook.com/docs/graph-api/reference/ads_archive/) | Fora da UE, só devolve anúncios sobre temas sociais, eleições ou política | **Não cobre anúncios comerciais veiculados só no Brasil.** Consulta assistida no site |
| [Hashtags do Instagram](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/hashtag-search) | Exige App Review; 30 hashtags por semana | Desativada |
| [Publicação no Instagram](https://developers.facebook.com/documentation/instagram-platform/content-publishing) | Conta profissional, aplicativo e permissões. A página cita limites de 100 e de 50 posts por dia | Desativada; Buffer antes |
| [Marketing API da Meta](https://developers.facebook.com/documentation/ads-commerce/marketing-api/get-started/authorization) | Versão atual [v27.0](https://developers.facebook.com/documentation/ads-commerce/marketing-api/marketing-api-changelog). Para a própria conta, basta o acesso padrão a `ads_read` e `ads_management` | Viável para a tryvinsoft; contas de clientes exigem acesso avançado |
| [TikTok Research API](https://developers.tiktok.com/products/research-api/) | Só pesquisa não comercial | Não serve ao estúdio |
| [Publicação no TikTok](https://developers.tiktok.com/docs/en/content-posting-api-get-started) | Sem auditoria, o post fica privado | Desativada |
| [Google Trends API](https://developers.google.com/search/apis/trends) | Alfa, por candidatura | Consulta assistida |
| Open Higgsfield Skills | Guia de direção local; modelos não instalados | Referência, não gerador |
| Higgsfield (serviço) | Sem integração nem conta conferida | Fora do plano até haver necessidade e custo aprovado |
| Remotion | Não está no repositório. Existem skills no Claude deste computador, sem equivalente no Codex | Não adotar agora; HyperFrames e o motor próprio cobrem o uso atual |

## Problemas encontrados

1. **`tts-generate` não tem teto de gasto.** Exige aprovação do storyboard e `--allow-paid`, mas não `--max-usd` como `voice-generate`. Corrigir no início da Fase 2.
2. **Aprovação só conhece storyboard.** O schema fixa `subject: storyboard`; publicar e anunciar precisam de aprovação própria.
3. **Autorização de gasto não é um dado.** O teto vive no texto da referência e no argumento do comando. Não há soma por marca ou mês.
4. **Custo de IA dos agentes não é medido.** Tokens das sessões não chegam ao repositório.
5. **Credenciais são globais.** O `.env` não separa marcas.
6. **`universal.json` é linear e está defasado.** Marca como planejadas etapas com ferramenta, como narração, motion e legendas, e obriga lip sync antes do som.
7. **A busca não filtra por marca.** O RAG indexa todas as produções juntas; isso vazaria contexto entre clientes.
8. **Não há integração contínua.** Os testes só rodam quando alguém os executa.
9. **Nenhuma avaliação por audição.** O Revisor não pode dar nota de som sozinho.
10. **Dados de audiência inexistentes.** As notas de retenção são hipóteses.

O item 7 só afeta clientes futuros: hoje só há a marca do próprio usuário.
