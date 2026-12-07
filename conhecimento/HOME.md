---
id: vault-home
titulo: Conhecimento compartilhado do estúdio
tipo: indice
categoria: boas-praticas
descricao: Índice central do Vault compartilhado e estado das categorias.
tags:
- boas-praticas
ferramentas: []
fontes:
- ../documentacao/OBSIDIAN.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias:
- vault-metadata
projetos: []
testes: []
limitacoes:
- Global/Local Graph, Canvas e Bases abertos em perfil isolado; plugins comunitários e uso mobile não testados.
agente_responsavel: codex
---

# Conhecimento compartilhado do estúdio

Este é o único Vault de Codex, Claude Code e do usuário. Markdown e Git são a fonte de verdade; a interface Obsidian é opcional para o pipeline. Primeiro pesquise uma técnica existente, leia o status e a evidência, depois abra só os trechos relevantes. Não carregue todo o Vault no contexto.

Navegação: [[METADADOS]] · [[FERRAMENTAS]] · [[PROMPTS]] · [[workflows/CONHECIMENTO]] · [[workflows/PRODUCAO]] · [[catalogo.base|Catálogo Bases]] · [[canvas/producao.canvas|Canvas de produção]].

Grafos utilizáveis: [Global Graph offline](../documentacao/grafos/global.html) · [Local Graph de produto/luz](../documentacao/grafos/local-product-geometry-light-depth-1.html) · [Comandos e uso nativo no Obsidian](../documentacao/GRAFOS.md).

| Categoria | Conteúdo existente | Escopo atual |
| --- | --- | --- |
| Cinematografia | [[product-animation/GEOMETRIA-E-LUZ]] | Fundamentos/câmera; acabamento cinematográfico pendente |
| Direção de arte | [[direcao-de-arte/SISTEMAS-VISUAIS]] | Metodologia em uso experimental |
| Storytelling | [[storytelling/FALA-NATURAL]] · [[storytelling/HISTORIA-INFANTIL]] · [[workflows/PRODUCAO]] | Oralidade em português e história infantil; outras técnicas narrativas planejadas |
| Motion graphics | [[motion-design/TECNICAS]] | Técnicas e subset CPU; qualidade final por produção |
| Animação 2D | [[animacao-de-interface/ESTADOS]] · [[experimentos/teatro-de-papel]] | UI/máscaras/cursores; bonecos de papel articulados |
| Animação 3D | [[product-animation/GEOMETRIA-E-LUZ]] | Mesh simples CPU; animação avançada planejada |
| Modelagem | [[product-animation/GEOMETRIA-E-LUZ]] | Proxies geométricos; modelagem fiel depende de medidas |
| Rigging | — | Planejado; sem rig validado ainda |
| Movimentação de câmera | [[product-animation/GEOMETRIA-E-LUZ]] | Perspectiva/orbita de estudo; linguagem por projeto |
| Iluminação | [[product-animation/GEOMETRIA-E-LUZ]] | Lambert CPU; PBR/DOF Blender não validados |
| Engenharia de áudio | [[ferramentas/ffmpeg]] | Inspeção/mixagem; evidências no relatório do estúdio |
| Sound design | [[ferramentas/earshot]] · [[ferramentas/real-sfx]] | Pesquisa; geração/seleção real pendente |
| Narração | [[ferramentas/fish-audio]] · [[ferramentas/elevenlabs]] · [[ferramentas/vozes-locais]] | Serviços pesquisados; vozes/custos pendentes |
| Lip sync | [[ferramentas/open-higgsfield-skills]] | Planejado; nenhum alinhamento labial validado |
| Legendagem | [[ferramentas/whisper]] · [[ferramentas/ffmpeg]] | Fontes/contratos; conferir backend e timestamps |
| Edição | [[tecnicas-de-edicao/CORTES-DE-FALA]] · [[tecnicas-de-edicao/EDICAO-SEMANTICA]] · [[tecnicas-de-edicao/UMA-CAMERA-VARIOS-ANGULOS]] · [[ferramentas/ffmpeg]] · [[workflows/PRODUCAO]] | Cortes e motion por fala testados com voz sintética |
| Folhas de estilo | [[folhas-de-estilo/FOLHAS]] · [[analise-de-referencias/APRENDER-ESTILO]] | 19 folhas experimentais; nenhum demonstrativo aprovado |
| Efeitos visuais | [[efeitos-visuais/BIBLIOTECA]] | 53 efeitos testados em cena sintética |
| Retenção | [[retencao/PRINCIPIOS]] | Hipóteses, sem dados de audiência |
| Renderização | [[ferramentas/ffmpeg]] · [[ferramentas/hyperframes]] | CPU subset; integrações externas pendentes |
| Inteligência artificial | [[ferramentas/flux]] · [[ferramentas/ltx]] · [[ferramentas/comfyui]] | Pesquisa de modelos, recursos e licenças |
| Ferramentas | [[FERRAMENTAS]] | 16 fichas-ponte; manual canônico fora do Vault |
| Prompts | [[PROMPTS]] | 4 estudos originais de @o.bonatti conectados sem duplicar texto |
| Referências | [[analise-de-referencias/FERNANDO-DS]] · [[PROMPTS]] · [[direcao-de-arte/SISTEMAS-VISUAIS]] | Autoria preservada; análise de vídeo depende de arquivo real |
| Vídeos virais | — | Planejado; nenhum dado de audiência verificado |
| Workflows | [[workflows/PRODUCAO]] · [[workflows/CONHECIMENTO]] | Execução audiovisual e ciclo de conhecimento |
| Experimentos | [[experimentos/teatro-de-papel]] · [[experimentos/edicao-por-fala]] · [[experimentos/ffmpeg-timeline]] · [[workflows/CONHECIMENTO]] | Execução local registrada; templates não contam como resultados |
| Erros e soluções | [[METADADOS]] | Roteiro disponível; incidentes reais serão documentados quando observados |
| Boas práticas | [[METADADOS]] · [[publicidade/CLAIMS-E-CONTINUIDADE]] | Somente escopo comprovado pode ser promovido |

As categorias planejadas são entradas deste índice; diretórios/notas surgem quando houver técnica, projeto ou experimento concreto. Nenhum link acima inventa um conteúdo ainda inexistente.

`planejado` significa proposta; `experimental`, estudo ou aplicação sem evidência suficiente; `testado`, execução reproduzível com resultados; `validado`, evidência e revisão no escopo descrito; `desatualizado`, informação preservada mas sem recomendação de uso. O status não se propaga automaticamente às ferramentas, à campanha ou aos agentes. Leia [[METADADOS]].

No terminal da raiz do repositório: `.venv/bin/python studio.py knowledge-search "materiais" --limit 5`, `knowledge-check` e `knowledge-maturity`. Consultas específicas podem usar `--status validado --category motion-graphics`; zero resultados é uma lacuna real, não autorização para chamar experimento de boa prática. Registro de métricas de consulta é opcional com `--record`.

[Como abrir o Vault e recursos avaliados](../documentacao/OBSIDIAN.md). [RAG textual em piloto](../documentacao/RAG_STRATEGY.md). Graph RAG e multimodal não foram ativados.
