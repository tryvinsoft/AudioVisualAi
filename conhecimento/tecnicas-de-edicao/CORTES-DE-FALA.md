---
id: tech-cortes-de-fala
titulo: Cortes de fala por áudio e texto
tipo: tecnica
categoria: edicao
descricao: Retirar pausas e tomadas repetidas sem cortar palavras, com limites definidos pelo estilo.
tags:
- edicao
- cortes
- fala
ferramentas:
- FFmpeg
- Whisper
fontes:
- https://fernandods.com.br/centraldeMateriais/motion/
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias:
- ref-fernando-ds
projetos: []
testes:
- testes/test_editing.py
limitacoes:
- Testado com tons e voz sintética; gravação humana com ruído de sala pendente.
- Repetição retórica pode parecer retomada.
- Não identifica quem fala nem avalia emoção.
agente_responsavel: claude
skills:
- smart-cutting
workflows:
- talking-head
- tutorial
- reels
- podcast
---

# Cortes de fala por áudio e texto

O áudio decide **onde** cortar; a transcrição decide **o quê**. O nível RMS a cada 10 ms separa fala de silêncio com um limiar relativo àquela gravação. Toda borda entre frases cai em silêncio medido, com folga antes e depois. Se voz e ruído estão próximos, nada é cortado e o plano avisa.

## Decisões

- **Pausa:** sai quando passa de `pausa_maxima_s`. Depois de pergunta ou reticências fica a pausa dramática.
- **Tomada repetida:** frases vizinhas com texto parecido formam um grupo. `ultima` guarda a final, `melhor` evita a que tem palavra interrompida ou hesitação, `manter` não mexe. Um “de novo” entre elas também sai.
- **Palavra incompleta:** sem tomada equivalente, vai para revisão em vez de ser apagada.
- **Enquadramento:** alterna em cortes e, em planos longos, entre palavras, sem retirar tempo.
- **Imagem congelada ou preta:** vira trecho a cobrir.

## Erro conhecido e solução

O Whisper tiny marcou a primeira palavra de vários trechos até 1 s antes da fala real. Isso jogava a palavra na frase anterior, escondia a tomada repetida e adiantava a legenda. O plano agora distribui as palavras entre as frases medidas, usando a pontuação para desempatar, e ajusta os tempos dentro de cada frase. Detalhes em [[experimentos/edicao-por-fala]].

Execução: `cut-plan`, skill `smart-cutting`, código em [cutting.py](../../core/studio/cutting.py).

Conexões: [[tecnicas-de-edicao/EDICAO-SEMANTICA]] · [[folhas-de-estilo/FOLHAS]] · [[retencao/PRINCIPIOS]] · [[ferramentas/whisper]] · [[ferramentas/ffmpeg]] · [[HOME]].
