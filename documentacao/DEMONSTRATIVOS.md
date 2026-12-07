# Quatro demonstrativos exportados

As quatro propostas abaixo possuem briefing, roteiro, Story Bible, storyboard visual com keyframes extraídos do vídeo, timeline, catálogo, dez arquivos de continuidade e animatic narrado. São materiais concretos para aprovação humana, produzidos com recursos locais originais. O usuário aprovou as quatro versões para exportação local em 7 de dezembro de 2026. Cada aprovação identifica os arquivos revisados por hash.

| Produção | Proposta e movimento | Storyboard | Animatic local | Duração |
|---|---|---|---|---|
| E se? | Bia reage à pausa fantástica da gravidade; articulação de braços/pernas, caneca e objetos flutuantes, contador e retorno | [Cenas e keyframes](../projetos/proposta-e-se-gravidade/storyboard/STORYBOARD.md) | [Assistir](../projetos/proposta-e-se-gravidade/previews/animatic.mp4) | 220 frames, 9,17s |
| POV | Caminhada por corredor em perspectiva; mão alcança botão, porta abre e revela a estufa | [Cenas e keyframes](../projetos/proposta-pov-estufa/storyboard/STORYBOARD.md) | [Assistir](../projetos/proposta-pov-estufa/previews/animatic.mp4) | 219 frames, 9,125s |
| Comercial narrado | Produto e marca fictícios Lume; volume em rotação, mudança de escala, tipografia e hero shot | [Cenas e keyframes](../projetos/proposta-comercial-lume/storyboard/STORYBOARD.md) | [Assistir](../projetos/proposta-comercial-lume/previews/animatic.mp4) | 220 frames, 9,17s |
| Edição de bruto | Seleção e corte de três tomadas de bancada, sobre um original sintético de 20 segundos preservado no catálogo | [Cenas e keyframes](../projetos/proposta-edicao-bancada/storyboard/STORYBOARD.md) | [Assistir](../projetos/proposta-edicao-bancada/previews/animatic.mp4) | 216 frames, 9s |

Todos os animatics são 640×360, 24fps, MP4 H.264/AAC. Cada storyboard contém contact sheet, intervalos `[início, fim)`, câmera, ação, texto, voz e cues. SCRIPT.md, STORY_BIBLE.md, REFERENCES.md, DECISIONS.md e TASKS.md detalham intenção, insumos, limitações e ajustes pendentes. DEMO_RESULT.json e previews/animatic.qc.json registram o resultado técnico.

## O que está pronto para avaliar

- Ideia original, progressão em três cenas, enquadramentos propostos e duração.
- Personagem de desenho articulado, objetos em movimento e contador, no formato E se?. A gravidade é uma regra de fábula, sem alegação científica.
- Câmera em primeira pessoa num cenário procedural, interação ilustrada com mão/botão e revelação, no POV.
- Produto consistente, texto e narração em um comercial conceitual; Lume não é marca ou produto real anunciado pelo estúdio.
- Cortes reais na timeline e preservação do bruto sintético completo, no demonstrativo de edição.
- Voz-guia portuguesa sintetizada localmente, música e cues originais, legendas incorporadas e arquivos SRT/VTT separados.

A duração da fala foi medida antes de definir as cenas. A voz usa a biblioteca eSpeak NG instalada, acessada pela [API C oficial](https://github.com/espeak-ng/espeak-ng/blob/master/src/include/espeak-ng/speak_lib.h), mesmo sem executável `espeak` no PATH. É uma guia de tempo, com som sintético; não representa locução natural aprovada ou clonagem de voz. Música e cues são sinais procedurais de estudo. Não houve avaliação por audição direta nesta sessão.

## Revisão realizada e limites

Os quatro projetos passaram no validador de timeline/assets e na inspeção de decodificação, duração, frames, FPS e streams do QC. Storyboards/contact sheets foram inspecionados visualmente. O contador foi corrigido para mm:ss, e a abertura da porta foi vinculada ao gesto sobre um botão visível. A caneca pousa no marco do cue de retorno; versões anteriores de mídia foram preservadas no catálogo ou nos previews com nomes únicos.

O teste do comercial identificou uma divergência real de FPS na concatenação de cenas com durações diferentes. O núcleo foi corrigido para declarar durações exatas por frame e o animatic passou após nova renderização. Um arquivo gerado não foi aceito como válido antes do QC.

Os proxies usam desenho 2D e projeção de geometria simples em CPU. Não certificam materiais PBR, iluminação física, DOF, colisão, anatomia detalhada, atuação natural ou acabamento publicitário. A mão do POV é um elemento 2D sobre o cenário em perspectiva. Nenhum personagem fala em quadro nestas propostas: a voz é narração fora de quadro, portanto não há alegação de lip sync.

O bruto foi criado pelo script local, não captado por câmera ou recebido de cliente. Seu demonstrativo prova seleção, cortes, áudio e legendas, sem comprovar transcrição de filmagem, seleção semântica de tomadas humanas, correção de cor de câmera ou remoção automática de silêncios. Esses testes exigem insumo real e continuam pendentes.

## Referências e autoria

A pesquisa local consultou as notas de motion design, geometria, câmera e áudio do vault, além dos estudos creditados em MOTION_GRAPHICS_PROMPTS.md. Foram levantados candidatos externos, sem incorporar mídia:

- E se?: [candidato de vídeo sobre gravidade](https://www.youtube.com/watch?v=EqkRVbaBxtg), localizado pela pesquisa; a página do vídeo não ficou acessível à ferramenta, sem inspeção audiovisual ou métricas verificadas.
- POV: [Frostbyte, 2023](https://vimeo.com/829120770), página de um curta em laboratório; direitos reservados explicitamente, sem download ou cópia de imagem, som ou sequência.
- Comercial: [canal oficial do Notion](https://www.youtube.com/channel/UCoSvlWS5XcwaSzIcbuJ-Ysg), candidato para pesquisa de demonstração de interfaces; nenhum anúncio específico foi recriado.
- Edição: [documentação oficial de trim do Premiere](https://helpx.adobe.com/premiere/desktop/edit-projects/trim-clips/trim-a-clip.html), referência técnica textual, sem utilizar material bruto externo.

Isso não equivale à análise de três a cinco vídeos de alto desempenho por produção. URLs, acesso, métricas e observação cena a cena estão explicitados como lacunas em REFERENCES.md. Antes da produção definitiva, completar essa pesquisa com referências acessíveis e insumos autorizados. Todos os visuais, roteiros, movimentos, música e cues incorporados nos animatics são originais e procedurais.

## Reproduzir e continuar

Use um destino novo para reconstruir os quatro projetos sem substituir trabalho existente:

```bash
.venv/bin/python scripts/build_demonstratives.py --base /tmp/nova-revisao-estudio
```

`--only what-if`, `--only pov`, `--only commercial` ou `--only raw-edit` restringe a geração a um formato. O script usa o mesmo CLI para criar projetos, importar recursos, validar, renderizar e registrar checkpoint. Ele não acessa a rede, não baixa modelos, não chama APIs pagas, não registra aprovação e não usa `--final`.

A reconstrução dos quatro projetos foi executada num destino inicialmente vazio em `/tmp/ai-studio-demos-clean-20261207`: todos os assets foram regenerados, os quatro QC passaram, as durações em frames corresponderam às propostas e as aprovações continuaram vazias. [Relatório da reconstrução](demonstratives-rebuild.json). Esse teste verifica um destino limpo no ambiente local com as mesmas dependências instaladas; ainda não comprova execução em outro sistema operacional.

Requisitos locais: ambiente Python do repositório, FFmpeg/FFprobe, Pillow, biblioteca `libespeak-ng` com dados/voz pt-br e fontes DejaVu Sans nos caminhos documentados no script. Não é preciso GPU. Se um requisito faltar, o procedimento deve informar a ausência antes de qualquer instalação; não há instalação automática.

Vídeos e WAVs ficam fora do Git conforme a política do estúdio; os scripts, JSON, documentos e keyframes leves permitem reconstrução. Para transferir uma produção já revisada, transportar também media/ e os previews necessários, preservando caminhos relativos; executar `validate` para conferir os hashes. Regerar um recurso altera seu checksum e deve ser tratado como nova revisão.

Para retomar uma das propostas do checkout:

```bash
.venv/bin/python -m studio status projetos/proposta-e-se-gravidade
.venv/bin/python -m studio validate projetos/proposta-e-se-gravidade
.venv/bin/python -m studio plan projetos/proposta-e-se-gravidade
```

Leia os dez arquivos, SCRIPT, Story Bible e storyboard. Recolha ajustes do usuário sobre ideia, cenas, câmera, textos e tempo; depois revise a fonte e os documentos pertinentes. Alterações criativas geram nova revisão. A autorização registrada cobre a exportação local das versões indicadas abaixo.

## Arquivos de entrega

MP4 H.264/AAC a 640 × 360 e 24 fps. As legendas SRT/VTT acompanham cada MP4. O título de revisão nos storyboards identifica a cópia que foi apresentada ao usuário. O registro de aprovação posterior está em approvals.json.

- **Lume — uma ideia acende outra** · [MP4](../projetos/proposta-comercial-lume/exportacoes/final-all-a5e224be16.mp4) · [SRT](../projetos/proposta-comercial-lume/exportacoes/final-all-a5e224be16.srt) · [VTT](../projetos/proposta-comercial-lume/exportacoes/final-all-a5e224be16.vtt) · [QC](../projetos/proposta-comercial-lume/exportacoes/final-all-a5e224be16.qc.json)
- **E se a gravidade fizesse uma pausa?** · [MP4](../projetos/proposta-e-se-gravidade/exportacoes/final-all-8ed580651e.mp4) · [SRT](../projetos/proposta-e-se-gravidade/exportacoes/final-all-8ed580651e.srt) · [VTT](../projetos/proposta-e-se-gravidade/exportacoes/final-all-8ed580651e.vtt) · [QC](../projetos/proposta-e-se-gravidade/exportacoes/final-all-8ed580651e.qc.json)
- **Bancada — do bruto ao detalhe** · [MP4](../projetos/proposta-edicao-bancada/exportacoes/final-all-9ef6752e35.mp4) · [SRT](../projetos/proposta-edicao-bancada/exportacoes/final-all-9ef6752e35.srt) · [VTT](../projetos/proposta-edicao-bancada/exportacoes/final-all-9ef6752e35.vtt) · [QC](../projetos/proposta-edicao-bancada/exportacoes/final-all-9ef6752e35.qc.json)
- **POV: a estufa da aurora** · [MP4](../projetos/proposta-pov-estufa/exportacoes/final-all-c37ff294d9.mp4) · [SRT](../projetos/proposta-pov-estufa/exportacoes/final-all-c37ff294d9.srt) · [VTT](../projetos/proposta-pov-estufa/exportacoes/final-all-c37ff294d9.vtt) · [QC](../projetos/proposta-pov-estufa/exportacoes/final-all-c37ff294d9.qc.json)
