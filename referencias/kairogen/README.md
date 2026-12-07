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

Alternativa grátis, na própria GPU: [comparação de modelos, licenças e roteiro](../../documentacao/VARIOS_ANGULOS.md).
