# Uma câmera, vários ângulos — Kairogen

Autor: **Gabriel Adamuchi** (@adamuchi.gabriel). Artigo: “1 câmera, 9 ângulos: o workflow Seedance 2.5 Edit + Claude (com os prompts)”, de 2026-11-03. Fonte: <https://app.kairogen.ai/blog/video-parado-vira-dinamico-varios-angulos>. Consulta em 2026-12-07.

O texto e os prompts pertencem ao autor e não foram copiados. Aqui fica o estudo em palavras próprias. Os vídeos da página não foram examinados, só o texto. A Kairogen vende o serviço usado no artigo: trate os resultados como demonstração do fornecedor.

## O que o artigo ensina e o que fizemos

O artigo não fala de zoom ou recorte. Um modelo de vídeo refaz a imagem a partir do take.

| Técnica do artigo | No estúdio, local | No estúdio, preparo para IA |
|---|---|---|
| Take único, fixo, aberto e com áudio limpo | Recomendação de gravação na skill | Mesma entrada |
| Outras câmeras para a mesma atuação: lateral, de cima, close, mãos | `angle-plan` e `angulo-virtual`; aproximação por recorte | Câmeras de `refilm-plan` |
| Trechos de 10 a 20 s | Não se aplica | Corte automático em pausas |
| Câmera descrita segundo a segundo | `marcas` ancoradas na fala | Linha do tempo no prompt |
| Segundo N da saída é o segundo N do original | Garantido: é o mesmo vídeo | Trava escrita no prompt, com as ações principais |
| Luz: dia, noite, lâmpada, azul frio | `mudanca-de-luz`, por cor | `--change` |
| Troca de ambiente, roupa e objeto | `troca-de-cenario`, só o fundo e com máscara | `--change` |

`camera-na-mao`, a regra de planos vizinhos distintos e o descarte por nitidez são do estúdio.

## Custo da versão com IA

O artigo não informa preço. Na [página da fal](https://fal.ai/models/bytedance/seedance-2.5/us/reference-to-video), em 2026-12-07, o Seedance 2.5 custava cerca de US$ 0,47 por segundo em 720p e US$ 1,16 em 1080p, cobrando entrada e saída quando há vídeo de referência. Por essa conta, refazer 10 s em 1080p fica perto de US$ 23, por tentativa. O preço na Kairogen não foi consultado.

Não confirmado: duração máxima do vídeo de entrada, preservação do áudio original, regra para rostos reais e termos de uso comercial.

## Alternativas na própria GPU

Pesquisa de 2026-12-07, por leitura de páginas e código. Nenhum modelo foi baixado ou executado.

| Opção | Memória | O que faz | Limites |
|---|---|---|---|
| [WanGP](https://github.com/deepbeepmeep/WanGP) com LTX-2.3 e [CrossView](https://huggingface.co/Cseti/LTX2.3-22B_IC-LoRA-CrossView-Prompt) | WanGP declara LTX-2 a partir de cerca de 10 GB de VRAM; 32 GB de RAM recomendados pela comunidade | Segunda câmera, com ângulo, altura e distância escolhidos | LoRA v0.9, prova de conceito; até cerca de 60° e melhor em mudanças pequenas. Não achamos teste em 12 GB |
| [ReAngle](https://github.com/Tekholms-LW/ReAngle) | Declara 12 a 16 GB; medido só em 16 GB, com pico de 15,3 GB | Órbita de 10 a 20° | 352×640, até 5 s; o rosto muda ao longo do clipe |
| [ReCamMaster 1.3B](https://huggingface.co/KlingTeam/ReCamMaster-Wan2.1) | Modelo leve, sem número confirmado | Movimento de câmera sobre o take | Começa no mesmo ângulo do original e usa 81 frames |

Escolha para o primeiro teste: a primeira linha, por ser a única que troca o ângulo desde o primeiro frame com folga declarada em 12 GB. O download estimado é de 35 a 40 GB. O PC do estúdio, com 4 GB de VRAM e 7,5 GB de RAM, não serve para ela.

Licenças: CrossView é Apache-2.0. O LTX-2 é gratuito, inclusive para uso comercial, abaixo de US$ 10 milhões de faturamento anual. O WanGP permite uso local e venda das saídas, com crédito, e proíbe revender ou hospedar o programa. Confira os termos antes de publicar.

Os ajustes gerados foram conferidos no código do WanGP, commit `58031cd9`. Falta o `--dry-run` real.
