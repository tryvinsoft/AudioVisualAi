---
name: multi-angle-editing
description: Transforma uma gravação de câmera única e parada em vídeo com vários ângulos, mudança de luz ou de cenário, por recorte local ou preparando trechos e prompts para refilmagem por IA; use quando o take for fixo e o usuário quiser dinamismo.
---

Leia `STUDIO.md`, `conhecimento/tecnicas-de-edicao/UMA-CAMERA-VARIOS-ANGULOS.md` e a skill `smart-cutting`. A ideia vem de Gabriel Adamuchi (Kairogen); mantenha o crédito em `referencias/kairogen/README.md`.

Escolha o caminho antes de editar e diga ao usuário o que cada um entrega:

- **Recorte local, grátis e padrão.** Muda distância, posição e perspectiva aparente. Não mostra o que a câmera não viu.
- **Refilmagem na própria GPU, grátis e experimental.** Pede outro PC com cerca de 12 GB de VRAM. Ainda não executada pelo estúdio.
- **Refilmagem por IA, paga.** Cria um ângulo novo de verdade, com risco de alterar rosto, mãos e boca. O estúdio só prepara os arquivos.

## Recorte local

1. Extraia um frame e olhe: marque o rosto, do topo da testa ao queixo, e as mãos ou o objeto, em frações do quadro. Não há detecção automática.
2. Calcule os planos e abra a folha de contato. Leia `descartados` e `warnings`.

```bash
python3 -m studio angle-plan take.mp4 --face 0.42,0.36,0.58,0.48 --hands 0.36,0.56,0.64,0.70 --contact angulos.jpg --output angulos.json
```

3. Em `angulos.json`, preencha `marcas` nos pontos em que a fala pede um plano. As mãos só entram assim. O resto alterna sozinho nos cortes.

```json
"marcas": [{"ancora": "olha isto", "plano": "maos", "motivo": "Mostra o produto citado"}]
```

4. Monte com `edit-init … --angles angulos.json`, gere o preview e confira cada troca: rosto inteiro, olhar, mãos no quadro e nitidez no close.

O formato do plano precisa ser o da folha; para outro, refaça com `--width` e `--height`. Plano com giro usa `angulo-virtual`; se o rosto deformar, zere `giro` e `inclinacao`.

Complementos pela skill `motion-effects`: `camera-na-mao`, `camera-segue` (com `track-object`), `mudanca-de-luz` e `troca-de-cenario`, que exige máscara da pessoa. Use um por vez e com motivo na fala.

## Refilmagem na própria GPU

Usa o WanGP com LTX-2.3 e a LoRA CrossView. Leia fontes, licenças e limites em `referencias/kairogen/README.md`. O primeiro uso baixa cerca de 35 a 40 GB: confirme com o usuário o download, a placa, a RAM e o disco do PC que vai rodar.

```bash
python3 -m studio refilm-plan take.mp4 --engine local --output-dir refilmagem-local --cameras lateral-esquerda,close,lateral-direita
```

Cada trecho tem até 5 s e uma câmera. No PC com GPU, com o WanGP instalado e a LoRA em `loras/ltx2/`, valide e gere um trecho só:

```bash
python3 scripts/refilm_local.py refilmagem-local PASTA_DO_WANGP --python PYTHON_DO_WANGP --only trecho-01 --dry-run
```

Sem `--dry-run`, o script gera a imagem e devolve o áudio original em `trecho-01-refilmado.mp4`. Meça tempo e VRAM, compare rosto, boca e mãos com o original, e só então rode os demais. Prefira mudanças pequenas de ângulo.

## Refilmagem por IA

```bash
python3 -m studio refilm-plan take.mp4 --output-dir refilmagem --transcript transcript.json --cameras medio-lateral,plongee,close,maos --actions acoes.json --price-per-second PRECO_DO_DIA
```

O comando corta trechos de 10 a 20 s em pausas e escreve um prompt por trecho, com a câmera segundo a segundo e a atuação travada no tempo do original. Nada é enviado. Revise os prompts: descreva a pessoa em `--people`, a mudança de luz ou cenário em `--change`, e ponha `maos` no momento do gesto.

Antes de gerar: consulte preço e termos atuais, confirme se a entrada também é cobrada, e obtenha do usuário autorização de custo, teto e consentimento de quem aparece para enviar o rosto ao serviço. Comece por um trecho curto.

Na volta, confira se a duração é igual à do trecho e compare rosto, boca e mãos com o original em vários frames. Importe com `add-asset`, troque a imagem só nas cenas aprovadas e mantenha o áudio original. Identifique a imagem gerada por IA quando a plataforma exigir.

## Para gravar melhor

Câmera fixa, plano aberto com a pessoa inteira, áudio limpo e 4K. Em 1080p, o close costuma ser descartado por falta de nitidez.
