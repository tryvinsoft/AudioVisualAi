---
name: smart-cutting
description: Planeja cortes de gravações faladas por energia do áudio e transcrição, retirando pausas e tomadas repetidas sem cortar palavras; use para limpar ou apertar uma gravação bruta.
---

Leia `STUDIO.md` e `conhecimento/tecnicas-de-edicao/CORTES-DE-FALA.md`. Trabalhe na raiz do repositório e nunca altere a gravação original.

```bash
python3 -m studio transcribe gravacao.mp4 DIR
python3 -m studio cut-plan gravacao.mp4 --transcript DIR/transcript.json --sheet FOLHA --output plano.json
```

Os parâmetros vêm da folha de estilo; não existe ajuste único para todo vídeo. Ajuste com `--set`, por exemplo `--set corte.pausa_maxima_s=0.6`. Os campos são `pausa_maxima_s`, `folga_antes_s`, `folga_depois_s`, `pausa_dramatica_s`, `tomada_repetida` (`ultima`, `melhor` ou `manter`), `similaridade`, `remover_muletas`, `alternar_enquadramento`, `plano_minimo_s` e `plano_maximo_s`.

Antes de aceitar o plano:

1. Leia cada item de `removed`. Em `tomada-repetida`, compare os textos: repetição retórica parece retomada e deve ficar.
2. Resolva `review`: palavra incompleta, palavra dobrada, hesitação e transcrição incerta pedem audição.
3. Se houver aviso de ruído, o plano não cortou nada. Trate o áudio ou corte à mão.
4. Em `cover`, decida entre B-roll, motion ou outra tomada para imagem congelada ou preta. Foco, tremor e pessoa fora de quadro não são detectados.

Para montar, siga `semantic-video-editing`. Se você não consegue ouvir o resultado, declare a audição das emendas como pendente; medir silêncio não prova que a fala soa natural.
