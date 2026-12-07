---
id: tech-uma-camera-varios-angulos
titulo: Uma câmera, vários ângulos
tipo: tecnica
categoria: edicao
descricao: Dar variedade de planos, luz e cenário a um take parado, por recorte local ou refilmagem por IA.
tags:
- edicao
- camera
- enquadramento
ferramentas:
- FFmpeg
- Pillow
fontes:
- https://app.kairogen.ai/blog/video-parado-vira-dinamico-varios-angulos
- https://fal.ai/models/bytedance/seedance-2.5/us/reference-to-video
- https://huggingface.co/Cseti/LTX2.3-22B_IC-LoRA-CrossView-Prompt
- https://github.com/deepbeepmeep/WanGP
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.1.0
status: testado
dependencias:
- tech-cortes-de-fala
- effects-library
projetos: []
testes:
- testes/test_angles.py
- scripts/build_multi_angle_demo.py
limitacoes:
- Testado com personagem desenhado e voz sintética; gravação humana pendente.
- Recorte e perspectiva não revelam o que a câmera não viu.
- Rosto e mãos são marcados à mão.
- Refilmagem por IA só preparada; nenhum modelo foi chamado.
- O caminho na própria GPU só foi testado com gerador simulado.
agente_responsavel: claude
efeitos:
- angulo-virtual
- camera-na-mao
- camera-segue
- mudanca-de-luz
- troca-de-cenario
skills:
- multi-angle-editing
workflows:
- talking-head
---

# Uma câmera, vários ângulos

A referência é o artigo de Gabriel Adamuchi, que refaz o take com um modelo de vídeo. [Estudo, créditos e custo](../../referencias/kairogen/README.md). O estúdio oferece uma versão local por recorte e deixa a versão com IA preparada.

## Como os planos são calculados

- O rosto marcado define a escala: cerca de 20% da altura no médio, 24% no lateral e 36% no close.
- Cada recorte informa a ampliação. Até 1× não há perda; acima de 2× o plano é descartado.
- Planos parecidos são descartados, e a ordem evita vizinhos semelhantes: corte entre quadros quase iguais parece erro.
- O movimento do rosto é rastreado e o plano avisa quando ele sai do recorte.
- As mãos só aparecem quando uma marca na fala pede.

## Experimento

Take desenhado de 2160×3840 e 16,5 s, com quatro frases do Piper, saída 9:16 em 1080×1920. Foram sete planos: aberto 0,5×, de cima 0,64×, médio 0,8×, laterais 0,96×, mãos 1,43× e close 1,44×. A edição ficou com 13 s e seis cenas, e o preview passou no QC técnico. Frames conferidos; áudio não ouvido. Para repetir: `scripts/build_multi_angle_demo.py PASTA_NOVA`.

## Erros encontrados e soluções

- **Plano aberto tratado como imagem congelada.** A pessoa ocupava poucos pixels e o limite de -55 dB cobria a fala com texto. Passou a -70 dB; congelamento real continua detectado.
- **Fio preto na borda do recorte.** O arredondamento do corte deixava uma linha de preenchimento. Cenas com `framing` agora são ajustadas direto ao tamanho da tela.

## Refilmagem na própria GPU

Hipótese a testar: LTX-2.3 quantizado com a LoRA CrossView, pelo WanGP, gera um ângulo próximo numa placa de 12 GB. `refilm-plan --engine local` corta trechos de até 5 s em pausas, a 24 fps e com 8n+1 frames, e `scripts/refilm_local.py` roda no outro PC e devolve o áudio original. Registrar no primeiro teste: placa, RAM, VRAM máxima, tempo por trecho e mudanças no rosto e na boca.

Escolha entre recorte, GPU própria e IA paga: [guia com custos e limites](../../documentacao/VARIOS_ANGULOS.md).

Execução: `angle-plan`, `edit-init --angles` e `refilm-plan`; código em [angles.py](../../core/studio/angles.py) e [camera.py](../../core/studio/effects/camera.py).

Conexões: [[tecnicas-de-edicao/CORTES-DE-FALA]] · [[efeitos-visuais/BIBLIOTECA]] · [[ferramentas/ffmpeg]] · [[HOME]].
